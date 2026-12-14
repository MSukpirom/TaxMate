set -e
cd /home/user/video
declare -A NM=([4]=ลดหย่อนที่มีอยู่แล้ว [5]=นับถอยหลัง7วัน [6]=ยื่นภาษีครั้งแรก [7]=เปิดยื่นปีใหม่ [8]=ใบ50ทวิคืออะไร [9]=ยังไม่ได้50ทวิ [10]=ฟรีแลนซ์ยื่นภาษี)
for N in 4 5 6 7 8 9 10; do
  d=cb/c$N; mkdir -p $d
  python3 clips_batch.py $N $d/clip.mp4 > $d/log.txt 2>&1
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $d/clip.mp4)
  python3 music.py $d/music1.wav $dur >/dev/null; python3 music2.py $d/music2.wav $dur >/dev/null
  python3 mix.py $d $dur $d/clip.mp4.sfx.txt
  out=/mnt/project-files/marketing/clip$N-${NM[$N]}; mkdir -p "$out"
  for pair in "m2:เพลงใหม่" "m1:เพลงเดิม" "pops:ไม่มีเพลง"; do
    a=${pair%%:*}; lab=${pair#*:}
    ffmpeg -y -v error -i $d/clip.mp4 -i $d/$a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$out/คลิป$N-${NM[$N]}-$lab.mp4"
  done
  cp cb/m$N.jpg "$out/ตัวอย่างภาพในคลิป$N.jpg"
  echo done $N $dur
done
