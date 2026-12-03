import json, logging, time, uuid
from datetime import datetime, timezone
import cv2
from ultralytics import YOLO
from src.config import *
from src.database import ensure_schema, insert_event
from src.vision import VEHICLES, estimate_color
logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(message)s",
 handlers=[logging.StreamHandler(),logging.FileHandler("logs/pipeline.log",encoding="utf-8")])
log=logging.getLogger("vehicle-analytics")
def heartbeat(running,message,run_id,inc,outc):
    HEARTBEAT_PATH.write_text(json.dumps({"running":running,"message":message,"run_id":run_id,
      "in_count":inc,"out_count":outc,"updated_at":datetime.now(timezone.utc).isoformat()}),encoding="utf-8")
def main():
    run_id=uuid.uuid4().hex[:8]; model=YOLO(MODEL_PATH)
    previous_side={}; saved=set(); inc=outc=0
    while True:
      try:
        stream=model.track(source=VIDEO_SOURCE,stream=True,persist=True,tracker="bytetrack.yaml",
          conf=CONFIDENCE,classes=list(VEHICLES),imgsz=IMAGE_SIZE,vid_stride=FRAME_SKIP,verbose=False)
        for result in stream:
          frame=result.orig_img.copy(); h,w=frame.shape[:2]; line=int(h*COUNT_LINE_POSITION)
          cv2.line(frame,(0,line),(w,line),(0,220,255),3)
          boxes=result.boxes
          if boxes is not None and len(boxes) and boxes.id is not None:
            ids=boxes.id.int().cpu().tolist(); coords=boxes.xyxy.cpu().numpy(); classes=boxes.cls.int().cpu().tolist()
            for tid,box,cid in zip(ids,coords,classes):
              if cid not in VEHICLES: continue
              x1,y1,x2,y2=map(int,box); cy=(y1+y2)//2; side="above" if cy<line else "below"
              key=f"{run_id}-{tid}"; label=VEHICLES[cid]
              cv2.rectangle(frame,(x1,y1),(x2,y2),(35,220,160),2)
              cv2.putText(frame,f"{label} ID:{tid}",(x1,max(20,y1-7)),cv2.FONT_HERSHEY_SIMPLEX,.55,(35,220,160),2)
              old=previous_side.get(tid)
              if old and old!=side and key not in saved:
                direction="IN" if old=="above" and side=="below" else "OUT"
                crop=result.orig_img[max(0,y1):max(1,y2),max(0,x1):max(1,x2)]
                try:
                  insert_event(key,label,estimate_color(crop),direction); saved.add(key)
                  if direction=="IN": inc+=1
                  else: outc+=1
                  log.info("Saved %s %s",direction,key)
                except Exception: log.exception("Database insert failed")
              previous_side[tid]=side
          cv2.putText(frame,f"IN: {inc}  OUT: {outc}",(18,40),cv2.FONT_HERSHEY_SIMPLEX,.9,(255,255,255),2)
          cv2.imwrite(str(PREVIEW_PATH),frame,[cv2.IMWRITE_JPEG_QUALITY,82])
          heartbeat(True,"Pipeline running",run_id,inc,outc)
        log.warning("Stream ended; reconnecting in 3 seconds"); time.sleep(3)
      except KeyboardInterrupt:
        heartbeat(False,"Stopped by user",run_id,inc,outc); break
      except Exception as exc:
        log.exception("Pipeline error: %s",exc); heartbeat(False,str(exc),run_id,inc,outc); time.sleep(5)
if __name__=="__main__": main()
