# FC6-SkullMine

Farming Crossing 6 (Minecraft 1.21.1, NeoForge)에 Society: Sunlit Valley의 **해골 광산(Skull Cavern)** 만 옮겨 오는 테스트입니다.
KubeJS 스크립트와 데이터만으로 되어 있어서, 모드팩의 `kubejs` 폴더에 덮어쓰면 됩니다.

원본: [Sunlit Valley Idle](https://github.com/blouflashdb/sunlit-valley-idle)(Society: Sunlit Valley의 1.21.1 NeoForge 포트, GPL-3.0), 커밋 `8a19121`.
그래서 이 저장소도 **GPL-3.0**입니다.

## 필요한 모드

| 모드 | FC6 기본 포함 | 역할 |
|---|---|---|
| KubeJS, Rhino | O | 스크립트 실행 |
| **LootJS** (NeoForge 1.21.1) | X → 추가 필요 | 광석 추가 드롭(전 정동석, 얼어붙은 정동석, 프리즈매틱 샤드) |

층 사이 밧줄은 이 팩이 직접 등록하는 `society:cavern_rope`라서 다른 모드가 필요 없습니다.

## 설치

1. CurseForge의 마크개발 프로필에 LootJS를 추가합니다.
2. 이 저장소의 `kubejs` 폴더를 프로필 폴더(⋯ → Open Folder)의 `kubejs` 폴더에 덮어씁니다.
   기존 파일은 바뀌지 않고 아래 파일만 추가됩니다.
   - `kubejs/startup_scripts/skullmine/`, `kubejs/server_scripts/skullmine/`
   - `kubejs/data/society/`, `kubejs/assets/society/`, `kubejs/assets/minecraft/atlases/blocks.json`
3. **새 월드**를 만들어 테스트합니다. 차원 설정이 바뀌면 기존 광산 차원과 맞지 않습니다.

## 구조

- 높이 144칸. 맨 위가 입구(1층, `cavern_top`)이고, 그 아래로 16칸짜리 층이 8개 있습니다.

| 층 | 바이옴 | 높이(y) |
|---|---|---|
| 1 | cavern_top (입구) | 136–143 |
| 2 | skull_caves | 120–136 |
| 3 | lush_caverns | 104–120 |
| 4 | frozen_caves | 88–104 |
| 5 | frozen_maelstrom | 72–88 |
| 6 | desert_caves | 56–72 |
| 7 | desert_fault | 40–56 |
| 8 | blackstone_caves | 24–40 |
| 9 | umbra_barrens | 8–24 |

- 몹 없음: 모든 바이옴의 스폰 목록을 비우고, 몬스터 방과 몹 스포너가 있는 구조물 6개를 뺐습니다.
- 캔 바위·광석·보급 상자는 **다음 날** 그 자리에 다시 생깁니다(청크를 처음 불러올 때 날짜를 비교).
- 밤 11시부터 느려지고, 새벽 2시부터 심장 소리, 아침 6시에 기절해서 집으로 돌아갑니다(벌금 없음).
- 층 사이 밧줄(`society:cavern_rope`): 위 블록이 없어져도 그대로 남고, 사다리처럼 타고 오르내리며, 부술 수 없습니다.
  밧줄을 덮은 바위·광석 위에는 **횃불**이 있어서 밧줄 위치를 알 수 있습니다. 바위를 캐면 횃불이 떨어지고, 바위가 다시 생길 때 횃불도 다시 생깁니다.
  (원본은 Farmer's Delight 밧줄이었고 위치 표시 횃불은 없었습니다.)
- 입구: 3×3 해골 돌 받침대(y 141) 가운데에 텔레포터, 네 모서리에 횃불이 있습니다.
- 다른 모드의 블록은 바닐라 블록으로 바꿨습니다(Create 아연 → 구리 광석, Oreganized 납/은 → 철/금 광석, Quark 강옥 → 자수정 등).

## 명령어

| 명령어 | 설명 |
|---|---|
| `/skullmine` | 지금 서 있는 x, z 위치의 광산 입구로 들어갑니다(자정 전까지만) |
| `/skullmine leave` | 침대(없으면 월드 스폰)로 돌아갑니다 |

입구 발밑의 텔레포터 블록을 우클릭해도 나갈 수 있습니다. 테스트용이라 누구나 쓸 수 있습니다.

## 아이템 (Sunlit 아이템을 그대로 등록, 나중에 바꿀 수 있음)

- 정동석 4종(정동석, 얼어붙은, 마그마, 전 정동석)과 그 안의 광물 42종, 프리즈매틱 샤드, 스파크스톤
- 정동석 파쇄망치: 반대 손에 정동석을 들고 우클릭하면 깨집니다
- 마법 로프(아래층 동굴로 순간이동), 마법 터널(바라보는 방향의 옆 동굴로 순간이동)
- 테스트용 조합법(`server_scripts/skullmine/skullmine_recipes.js`)
  - 정동석 파쇄망치: 철 주괴 2 + 막대기 2 (곡괭이 모양 대각선)
  - 마법 로프 2개: 실 3 + 엔더 진주 1
  - 마법 터널: 마법 로프 1 + 엔더 진주 1

텍스처는 원본(Society Tweaks, 저작권 보유)을 쓸 수 없어서 **바닐라 텍스처를 임시로** 씁니다
(`assets/minecraft/atlases/blocks.json`). `assets/society/textures/` 아래에 같은 경로의 png를 넣으면 그 텍스처가 우선 적용됩니다.

## 테스트 체크리스트

1. 게임이 켜지고 `logs/kubejs/startup.log`, `logs/kubejs/server.log`에 `[FC6-SkullMine] ... loaded`가 보이고 ERROR가 없다.
2. `/skullmine`으로 입장 → 횃불 4개가 있는 받침대의 텔레포터 위에 선다.
3. 횃불이 있는 바위를 캐면 밧줄이 남아 있고, 밧줄을 타고(또는 마법 로프로) 2~9층까지 내려가며 층마다 바이옴이 바뀐다.
4. 몹이 생기지 않는다.
5. 바위·광석을 캐면 드롭이 나온다(바위: 조약돌·정동석, 보급 상자: 마법 로프·석탄 등).
6. 광산 안에서 블록 설치가 막힌다(크리에이티브 제외).
7. `/time add 24000` 뒤 다시 들어가 같은 곳을 보면 캔 자리에 바위가 다시 생긴다.
8. `/skullmine leave`, 텔레포터 우클릭으로 나갈 수 있다.
9. 정동석 파쇄망치로 정동석이 깨진다.

## 다시 만들기

`kubejs/data`, `kubejs/assets`는 원본 포크에서 스크립트로 만듭니다. 층 수, 높이, 바꿀 블록은 스크립트 위쪽에서 고칩니다.

```sh
git clone https://github.com/blouflashdb/sunlit-valley-idle
python3 tools/build_from_fork.py ../sunlit-valley-idle
```

`kubejs/startup_scripts/skullmine`, `kubejs/server_scripts/skullmine`은 직접 고친 파일이라 스크립트가 건드리지 않습니다.
