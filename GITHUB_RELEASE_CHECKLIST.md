# GitHub 업데이트 배포 연결

업데이트 채널은 공개 저장소 `Muuuuoouuun/edb_make`의
GitHub Releases입니다. 설치된 앱은 로그인 없이 피드를 읽습니다. 그래서 게시된
설치 파일은 누구나 받을 수 있습니다. GitHub Actions 산출물과 Draft 릴리스는
앱이 읽을 수 없으므로 업데이트 주소로 쓰지 않습니다.

2026-12-02 기준 공개 Latest 릴리스는 없습니다. GitHub Actions의 저장소
secret 목록에는 `EDB_UPDATE_PIN`이 등록되어 있습니다. 목록으로는 값과 형식을
검증할 수 없습니다. 같은 목록에서 `EDB_QUALITY_GEMINI_API_KEY`는 확인되지
않았으므로 공개 빌드 전 보호된 검증 환경에서 사용 가능 여부를 확인합니다.
버그 신고는 별도 서비스 `https://reports.classin.cloud/v1/edb-reports`를 사용합니다.

## 주소는 워크플로가 만듭니다

`Build Installers`에서 `update_channel`(기본 켜짐)을 켜면 워크플로가 저장소
이름과 `version`으로 아래 주소를 만들어 앱에 넣습니다. 주소를 직접 입력하는
칸은 없습니다. `version=0.2.15`일 때의 예입니다.

| 용도 | 주소 |
| --- | --- |
| 피드 | `https://github.com/Muuuuoouuun/edb_make/releases/latest/download/update.json` |
| 릴리스 노트 | `https://github.com/Muuuuoouuun/edb_make/releases/tag/v0.2.15` |
| manifest | `https://github.com/Muuuuoouuun/edb_make/releases/download/v0.2.15/manifest.json` |
| Apple Silicon Mac | `https://github.com/Muuuuoouuun/edb_make/releases/download/v0.2.15/ClassInEDBMVP-macOS-arm64.dmg` |
| Intel Mac | `https://github.com/Muuuuoouuun/edb_make/releases/download/v0.2.15/ClassInEDBMVP-macOS-x64.dmg` |
| Windows | `https://github.com/Muuuuoouuun/edb_make/releases/download/v0.2.15/ClassInEDBMVP-Setup.exe` |

피드 하나에 세 설치 파일이 모두 들어갑니다. Intel Mac 앱은 피드의 `macos-x64`
항목을 읽고, Apple Silicon Mac 앱은 `macos` 항목을 읽습니다. 그래서 피드는
`macos_arch=both`(기본)로 두 Mac과 Windows를 한 번에 빌드할 때만 만들어집니다.

`latest` 주소는 Latest로 지정된 안정 버전 릴리스만 가리킵니다. Draft와
Prerelease는 이 주소에 나오지 않습니다. 설치 파일과 manifest는 버전별 주소라서,
다음 릴리스가 올라와도 내려받는 도중에 파일과 해시가 바뀌지 않습니다.

## 순서

1. 저장소 **Settings → Secrets and variables → Actions**의 `EDB_UPDATE_PIN`
   등록 상태를 확인합니다. PIN은 영문·숫자 4~12자리(대소문자 구분)이고, 저장소나 문서에 평문으로 적지 않습니다.
   이 PIN이 없는 설치본은 자동 설치를 할 수 없고 `다운로드 열기`만 됩니다.
   그래서 `update_channel=true`인데 이 secret이 없으면 빌드가 첫 단계(Release quality gate)에서 멈춥니다.
   PIN은 수업 중 실수로 업데이트하는 일을 막는 잠금입니다. 보안 장치는 아닙니다.
2. `Build Installers`를 master에서 실행합니다. `version`은 기본값이 없습니다.
   이미 설치된 어떤 버전보다 높은 번호를 넣습니다. `update_channel=true`,
   `macos_arch=both`, `verify_native_update=true`(모두 기본값)로 둡니다.
   `verify_native_update`를 끄면 실제 PIN 업데이트·재실행 확인이 빠지고, 3단계 스크립트가 멈춥니다.
   내부 배포는 `production_release=false`로 합니다.
   공개 서명·공증·라이선스 게이트는 [PACKAGING_MVP.md](PACKAGING_MVP.md)를 따릅니다.
3. 빌드 커밋을 대상으로 Draft Release `v<version>`을 만들고 다음 명령을 실행합니다.

   ```bash
   python scripts/stage_draft_release.py --repository Muuuuoouuun/edb_make --run-id <실행 ID> --version <version>
   ```

   이 스크립트는 같은 실행의 설치 파일 세 개(`ClassInEDBMVP-macOS-arm64.dmg`,
   `ClassInEDBMVP-macOS-x64.dmg`, `ClassInEDBMVP-Setup.exe`)와 `update.json`,
   `manifest.json`, `checksums.txt`가 버전·커밋·크기·SHA-256과 맞는지 확인합니다.
   설치 파일마다 실제 업데이트 확인 기록(`update-smoke.json`)이 같은 플랫폼·아키텍처·버전·커밋·SHA-256으로
   남아 있는지, `version`이 이미 게시된 어떤 정식 릴리스(Draft·Prerelease 제외)보다 높은지도 확인합니다. 하나라도 어긋나면 멈춥니다.
   확인이 끝나면 Draft에 첨부만 하고 게시하지 않습니다.
4. 게시가 승인되면 Draft를 게시하고 **Latest**로 지정합니다. 피드, manifest,
   설치 파일 주소가 로그인 없이 HTTP 200으로 열리는지 확인합니다.
5. Windows, Apple Silicon Mac, Intel Mac 설치본에서 각각 확인합니다. 업데이트
   확인, PIN 오류와 정상 입력, 교체 후 재실행, 세션·API 키 보존을 봅니다.
   `/api/app/update`의 `configured`와 `automaticUpdateReady` 값도 확인합니다.

## 업데이트 주소가 없는 설치본의 첫 교체

업데이트 메뉴에 채널이 설정되지 않은 0.2.14 이하와 일부 0.2.15 내부 설치본은
새 피드를 찾지 못합니다. 각 PC에서 업데이트 채널이 포함된 설치 프로그램을
**한 번 직접 실행**합니다. 기존 설치와 같은 위치에 덮어 설치하고, API 키와
세션이 있는 runtime 폴더를 보존합니다.

설치 후 앱을 열고 업데이트 메뉴에서 현재 버전과 채널 설정을 확인합니다.
최신 버전이라면 받을 업데이트가 없다고 표시됩니다. 다음 릴리스가 나오면
관리자 PIN으로 교체를 승인할 수 있습니다. 게시 전에는 Apple Silicon과 Intel용
설치 파일을 구분하고, Windows 서명과 macOS 공증을 확인합니다.
[EDB_MAKE_USER_GUIDE.md](EDB_MAKE_USER_GUIDE.md)의 설치 안내를 릴리스 본문에 넣습니다.

## 버그 신고 운영

신고 창의 전송 성공은 접수 번호가 반환됐을 때만 표시합니다. `/health` 정상은
서비스 준비 상태를 뜻하며 실제 신고 저장·회신 완료를 뜻하지 않습니다.
운영 신고 조회·해결 상태·회신 절차는 [reports_worker/README.md](reports_worker/README.md)를
따릅니다. 연락처가 없는 신고도 허용하며 회신 동의가 있는 경우에만 연락처를 보냅니다.
