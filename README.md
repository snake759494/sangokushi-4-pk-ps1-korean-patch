# 삼국지 IV with 파워업키트 (PS1) 비공식 한글패치

PS1 일본판 **三國志IV with パワーアップキット (SLPS-00979, Rev 1)** 비공식 한국어 패치입니다. 모든 문장을 직접 번역했습니다. (v1.0, 2026-12-23)

**[패치 다운로드](../../releases/latest)** · [기술 설명](docs/TECHNICAL.md) · [재빌드](docs/BUILD.md) · [변경 기록](CHANGELOG.md) · [권리 안내](RIGHTS.md)

릴리즈에는 패치 파일 `Sangokushi_IV_PK_PS1_KO_v1.0.xdelta` (약 35MB, 무압축) 하나만 있습니다. 게임 원본과 완성 이미지는 제공하지 않습니다.

![타이틀](docs/images/01_title.png)

## 게임 소개

『삼국지 IV』는 코에이의 역사 시뮬레이션 게임 시리즈 네 번째 작품입니다. PS1판은 확장판인 **파워업키트**를 합친 것으로, 1997년 9월 11일 일본에서 발매되었습니다. 후한 말의 군주가 되어 내정으로 도시를 키우고, 인재를 모으고, 외교와 계략, 전쟁으로 천하통일을 노립니다.

189년 동탁의 시대부터 235년 오장원 이후까지 시나리오 9개를 고를 수 있고, 삼고초려 같은 역사 이벤트가 영상과 함께 펼쳐집니다.

## 적용할 원본

| 항목 | 값 |
| --- | --- |
| 원본 Track 01 크기 | 236,627,664 바이트 |
| 원본 Track 01 MD5 | `90fda3e492377067078c091b213c8ea1` |
| 원본 Track 01 SHA-1 | `695c2804fb51b446d4e4c3b13af4e3f343d3f73a` |
| 원본 Track 01 SHA-256 | `acce02e6a3ea96412cbfcc0a16adec6bbcdcf6954d143749a62caea8101d2204` |
| xdelta 크기 | 36,500,250 바이트 |
| xdelta SHA-256 | `ef30cdf0616c62c802a09b1ed9213d5f64f95343af0e785c18244e519252385c` |
| 결과 Track 01 MD5 | `924741319a4d1995431fb19148f23b9d` |
| 결과 Track 01 SHA-256 | `3d9509b7a9b20b9259217eac97bb1b76c7751f1236449553c5c6d2500f4d998b` |

## 적용 방법
1. 위 해시와 일치하는 **원본 `.bin`/`.cue`** (Rev 1, 트랙 19개)를 준비합니다. CHD·PBP·ECM 등으로 변환한 이미지에는 적용할 수 없습니다.
2. xdeltaUI 같은 도구로 **Track 01** 에 xdelta를 적용합니다. (Patch = xdelta, Source File = 원본 Track 01 BIN, Output File = 새 파일명)
   ```
   xdelta3 -d -s "Sangokushi IV with Power-Up Kit (Japan) (Rev 1) (Track 01).bin" Sangokushi_IV_PK_PS1_KO_v1.0.xdelta "Sangokushi IV with Power-Up Kit (Japan) (Rev 1) [KR] (Track 01).bin"
   ```
3. Track 02~19(음악)는 원본을 그대로 씁니다. 결과 파일을 원본과 같은 폴더에 두세요.
4. 원본 `.cue` 를 복사해 이름을 바꾸고, 첫 번째 `FILE "..."` 줄만 새 Track 01 파일명으로 고칩니다.
5. 만들어진 `.cue` 를 DuckStation 등 PS1 에뮬레이터에서 실행합니다.

원본에서 만든 **상태저장(세이브 스테이트)** 은 불러오지 마세요. 이어 하기는 게임 안 메모리 카드 저장을 쓰세요.

## 한글화 범위
- 메뉴·명령·안내문, 무장 대사, 역사 이벤트, 엔딩, 도움말 전체 직접 번역 (기계 번역 사용하지 않음)
- 무장 이름, 무장 열전 454명, 도시·보물 이름
- 이름에 따라 은/는, 이/가, 을/를, 과/와를 자동으로 골라 표시
- 역사 이벤트 영상 3편(왕윤과 초선, 여포와 초선, 삼고초려)의 내레이션 한글 자막과 지도 속 이름
- 메뉴 버튼·날씨 등 그림 글자 (원본 글자의 위치·크기를 측정해 다시 그림)
- 글꼴: 나눔스퀘어 네오(글자·자막·타이틀 표기), 갈무리(아주 작은 글자)

### 그대로 둔 것
- 타이틀 로고는 가리지 않고, 화면 아래 검은 띠에 작게 "삼국지 IV with 파워업키트"를 넣었습니다.
- 음성·음악, 원래 영문인 표기(PRESS START BUTTON 등)는 원본 그대로입니다.

## 확인 범위와 알려진 한계
- 원본 → xdelta → 결과가 바이트 단위로 같은 것을 확인했습니다.
- DuckStation에서 고유 말풍선 대사 2,262개를 화면에 띄워 모두 확인했고, 역사 이벤트·일기토·전투·도시 점령·천하통일 엔딩·게임오버까지 봤습니다.
- 치트로 이벤트를 불러내 확인한 것이라 **처음부터 끝까지 이어서 플레이하지는 않았습니다.**
- 두 쪽짜리 메뉴 도움말은 게임에서 부르는 곳을 찾지 못해 실제 표시를 확인하지 못했습니다.
- **PS1 실기에서는 확인하지 않았습니다.**

문제를 발견하면 Issues에 상황과 화면을 함께 알려 주세요.

## 스크린샷
| | |
| --- | --- |
| ![시작 메뉴](docs/images/02_menu.png)<br>시작 메뉴 | ![시나리오 선택](docs/images/03_scenario.png)<br>시나리오 선택 |
| ![군주 선택](docs/images/04_ruler.png)<br>군주 선택 | ![전략 화면](docs/images/05_map.png)<br>전략 화면 |
| ![무장 정보](docs/images/06_status.png)<br>무장 정보 | ![보물](docs/images/07_item.png)<br>보물 |
| ![도시 정보](docs/images/08_city.png)<br>도시 정보 | ![군사의 조언](docs/images/09_advice.png)<br>군사의 조언 |
| ![내정 담당관](docs/images/10_domestic.png)<br>내정 담당관 | ![역사 이벤트](docs/images/11_event1.png)<br>역사 이벤트 |
| ![역사 이벤트](docs/images/12_event2.png)<br>역사 이벤트 | ![영상 자막 (삼고초려)](docs/images/13_movie1.png)<br>영상 자막 (삼고초려) |
| ![영상 자막 (천하삼분지계)](docs/images/14_movie2.png)<br>영상 자막 (천하삼분지계) | ![부대 편성](docs/images/15_formation.png)<br>부대 편성 |
| ![전투](docs/images/16_war.png)<br>전투 |  |

## 재빌드
번역문(`text/ko`)과 제작 도구(`tools`)를 공개합니다. 방법은 [docs/BUILD.md](docs/BUILD.md), 글꼴은 [docs/FONT_CREDITS.md](docs/FONT_CREDITS.md)를 보세요. 게임 원본·일본어 원문·글꼴 파일은 넣지 않았습니다.
