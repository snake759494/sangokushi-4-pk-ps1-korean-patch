# 직접 빌드하기

## 준비물
- 원본 디스크 이미지(README의 해시와 일치). 원본 폴더 아래에 `work` 폴더를 만들고 이 저장소의 `tools`, `text` 를 그 안에 둡니다. 모든 명령은 `work` 에서 실행합니다.
- Python 3.12 이상, `pip install pillow numpy`
- 글꼴: `FONT_CREDITS.md` 참고
- xdelta3

## 순서
1. `python tools/ext.py` — 원본 파일을 `orig/` 로 추출
2. `python tools/grpkr.py` — 그림 글자를 다시 그려 `build/files/` 에 저장
3. `python tools/build.py -full` — `[KR] (Track 01).bin` 과 `.cue` 생성 (동영상 자막 포함)
4. `python tools/verify.py` — 전체 섹터의 EDC/ECC와 파일 위치 검사
5. `xdelta3 -e -0 -S none -f -s 원본.bin 결과.bin 패치.xdelta`

## 검수 도구
- `emu.py`, `srv.py`, `c.py`, `boot.sh`, `start.sh` — DuckStation을 백그라운드로 띄워 키 입력·메모리 접근·화면 저장
- `bal.py`, `balgo.py` — 말풍선 대사를 차례로 화면에 띄워 확인
- `force.py`, `cheat.py` — 역사 이벤트 강제 발생, 세력·자원 조작

에뮬레이터 실행 파일은 `duck/s4_emu.exe` 이름으로 직접 준비해야 합니다. 도구는 제작 과정에서 쓴 그대로라 다른 환경에서는 손질이 필요할 수 있습니다.
