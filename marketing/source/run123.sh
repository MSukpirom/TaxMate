set -e
cd /home/user/video
MK=/mnt/project-files/marketing
run(){ # script dir out_prefix lab1(music2) lab2(music1)
  s=$1; d=$2; pre=$3; l1=$4; l2=$5
  mkdir -p $d; python3 $s $d/clip.mp4 > $d/log.txt 2>&1
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $d/clip.mp4)
  python3 music.py $d/music1.wav $dur >/dev/null; python3 music2.py $d/music2.wav $dur >/dev/null
  python3 mix.py $d $dur $d/clip.mp4.sfx.txt
  for pair in "m2:$l1" "m1:$l2" "pops:ไม่มีเพลง"; do a=${pair%%:*}; lab=${pair#*:}
    ffmpeg -y -v error -i $d/clip.mp4 -i $d/$a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$pre-$lab.mp4"; done
  echo done $s $dur
}
run render.py r1 "$MK/คลิป-ฤดูยื่นภาษี-2570" เพลงใหม่ มีเพลง
run render_clip2.py r2 "$MK/clip2-ลดหย่อนก่อน31ธค/คลิป2-ลดหย่อนก่อน31ธค" เพลงใหม่ เพลงเดิม
run render_clip3.py r3 "$MK/clip3-รายได้เสริม/คลิป3-รายได้เสริม" เพลงใหม่ เพลงเดิม
