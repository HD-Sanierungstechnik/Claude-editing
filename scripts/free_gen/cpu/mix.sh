cd /home/user/claude-editing/assets && ffmpeg -v error -y \
 -ss 126 -t 24.3 -i music/ES_Your-Greatest-Adversary_John-Utah.wav \
 -ss 183 -t 7 -i music/ES_Your-Greatest-Adversary_John-Utah.wav \
 -i sfx/roulette.wav -i sfx/boom.wav -i sfx/click.wav -i sfx/rain.wav -i sfx/lamp.wav -i sfx/shimmer.wav \
 -filter_complex "\
[0:a]volume='if(lt(t,3.2),0.55,1)':eval=frame[m1];[1:a]afade=t=out:st=4.8:d=1.2[m2];[m1][m2]acrossfade=d=0.3[mus];\
[2:a]atrim=0.2:2.0,asetpts=PTS-STARTPTS,afade=t=out:st=1.3:d=0.5,volume=1.0[rl];\
[3:a]asplit=2[b1][b2];[b1]volume=0.9,adelay=1550|1550[bo1];[b2]volume=0.55,adelay=5950|5950[bo2];\
[4:a]volume=1.2,adelay=5980|5980[ck];\
[5:a]atrim=10:14,asetpts=PTS-STARTPTS,afade=t=in:d=0.6,afade=t=out:st=3.0:d=1,volume=0.45,adelay=6300|6300[rn];\
[6:a]atrim=1.35:2.0,asetpts=PTS-STARTPTS,volume=1.4,adelay=12200|12200[lp];\
[7:a]asplit=2[s1][s2];[s1]volume=0.45,adelay=9350|9350[sh1];[s2]volume=0.6,adelay=23900|23900[sh2];\
[mus][rl][bo1][bo2][ck][rn][lp][sh1][sh2]amix=inputs=9:normalize=0:duration=first,atrim=0:30,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[out]" \
 -map "[out]" -ac 2 -c:a pcm_s16le /home/user/gen/audio/mix.wav
