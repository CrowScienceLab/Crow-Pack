# CrowPack v1.8

1.8에서는 압축 형식에 TAR.ZST를 추가했습니다. 도구 창에서 스마트 ZIP, 안전 분석, 중복 찾기, ZIP 복구, 증분 백업을 실행하고 작업을 순서대로 처리할 수 있습니다. [사용법과 제한 사항](docs/RELEASE-1.8.md)을 확인하세요.

## 1.6 변경 사항

노란 부리 까마귀 아이콘과 LED 라인 스타일을 적용하고 제품명을 CrowPack으로 통일했습니다.
압축 내부 폴더를 Explorer로 끌 때 하위 구조가 평탄화되거나 일부만 복사되던 문제를 수정했습니다.
큰 파일의 추출 준비는 백그라운드에서 진행합니다. 준비 중 버튼을 놓았다면 상태창의
준비 완료 안내 후 같은 항목을 다시 끌면 됩니다. 원본 압축 파일은 이동·삭제하지 않습니다.
홈 형식은 ZIP → 7Z → RAR → TAR.GZ → TAR.XZ → ALZ → EGG → CAB → ISO 순서입니다.
상세 검증 범위와 아직 필요한 수동 확인은 [1.6 검토 보고서](docs/V1.6-REVIEW.md)를 참고하세요.

## 주요 기능

- PDF 용량 조절: 무손실 정리부터 이미지 재압축까지 다섯 단계로 목적에 맞게 최적화.
- CBZ 만들기: 이미지들을 자연 정렬하여 만화·그림 문서로 묶고 미리보기.
- ISO 읽기/쓰기: 데이터 ISO의 파일을 탐색·복사하고 새 ISO 이미지를 생성.
- 파일명까지 암호화(7Z): 내용·파일명·폴더명 암호화, 비밀번호 확인·표시·생성·복사.
- Explorer로 선택 항목 드래그 추출, 여러 압축파일 일괄 해제.
- ZIP/7Z/TAR 계열 포맷 변환, 여러 파일 일괄 해제와 분할 압축.
- 자연 정렬 CBZ 이미지 문서 생성 및 탐색·선택 해제·미리보기.
- 다섯 기능이 항상 보이는 도구 화면, 단순 목록형 설정, 새 CrowPack 앱 아이콘.
- Windows 클래식 우클릭 메뉴 및 사용자별 확장자 등록.
- 일반 실행본은 실행 시 GitHub 최신 릴리스를 확인하고, 사용자 승인 후 설치 파일을 내려받아 SHA-256 검증 후 업데이트.
- MSIX는 실행 시와 수동 확인 시 Microsoft Store에서만 조회합니다. 새 버전이 있으면 동의 후 제품 페이지에서 업데이트를 선택합니다. Store 자체 자동 업데이트 설정은 유지됩니다.
- 첫 실행 또는 설정에서 파일 형식별 연결 상태 확인, Windows 기본 앱 설정 열기, 설치본의 바탕화면 바로가기 만들기.

보안·Windows 정책·검증 범위는 [v1.5 검증 문서](docs/V1.5-VALIDATION.md)를 참고하세요.

CrowPack은 Windows 10/11용 압축 파일 생성·해제 및 ISO 이미지 탐색·생성 데스크톱
앱입니다. 한국어 파일명 정규화와 로컬 전용 PySide6 WebEngine UI를 제공합니다.

- 제작: `Crow Science Lab`
- 플랫폼: Windows 10/11 64-bit
- Python: 3.11~3.14 (보안 갱신된 Pillow 13 필요, 배포본은 Python 3.12 기반)

## 지원 범위

| 포맷 | 목록 | 해제 | 생성 | 비고 |
|---|---:|---:|---:|---|
| ZIP | O | O | O | AES-256 비밀번호 지원 |
| 7Z | O | O | O | AES 암호화, `py7zr>=1.1.3` |
| TAR/GZ/BZ2/XZ/ZST | O | O | O | 링크 및 특수 파일 차단 |
| RAR | O | O | - | `rarfile` 외부 백엔드 필요 |
| CAB | 제한 | O | - | Windows `expand.exe` 사용 |
| ALZ/EGG | O | 실험적 | - | 일부 변형·분할·암호화 파일 미지원 |
| ISO | O | 파일 복사 | O | 데이터 ISO 생성(ISO 9660/Joliet/Rock Ridge), 부팅 ISO 제외 |

`DOCX`, `XLSX`, `PPTX`, `JAR`, `APK`처럼 ZIP 기반인 파일도 열 수 있습니다.

아카이브 목록의 우클릭 메뉴에서 그림 미리보기와 파일 복사를 사용할 수 있습니다.
ZIP은 삭제 및 폴더로 이동을 추가 지원하며, ISO와 기타 읽기 전용 형식은 복사만 지원합니다.
초기 화면의 `ISO 이미지` 버튼은 기본 읽기 탭과 만들기 탭을 한 창에 제공하며, 읽기 탭에
ISO 파일을 직접 끌어다 놓을 수 있습니다. `PDF 용량 조절` 버튼은
무손실 정리·문서 최적화·균형 압축·최소 용량·극한 압축의 다섯 프리셋을 제공합니다.
문서 분석 결과로 이미지·폰트·첨부파일 비중과 권장 단계를 표시하며, 일반 손실 프리셋은
저색상·흑백·투명 이미지를 포함해 자동 축소·재압축합니다. 극한 압축은 페이지를 120 DPI
이미지로 다시 구성하므로 링크·양식·주석·텍스트 선택 기능이 사라질 수 있습니다.
전자서명 또는 암호화된 PDF는 원본 보호를 위해 변경하지 않습니다.

압축 파일을 열면 모든 파일이 기본 선택됩니다. `Shift+클릭` 범위 선택, `Ctrl+클릭` 개별
선택과 마우스 오른쪽 버튼 드래그 연속 선택을 지원합니다. 설치하면 Windows에서 CrowPack을
지원 확장자를 열 앱 후보로 등록합니다. GitHub 설치본은 기본 앱이 없는 형식에 한해 Windows의
레거시 연결을 시도합니다. 연결 상태 조회와 기본 앱 변경은 앱의 Windows 설정에서 시작할 수 있습니다.

`도움말`에서 한국어/English를 선택하고 Black(기본), Bright Skyblue, White Pink
화면 테마를 바꿀 수 있습니다. 선택은 현재 Windows 사용자에게 저장됩니다. 앱과 파일 연결
아이콘은 대칭형 검은 까마귀와 압축 박스를 결합한 고해상도 디자인을 사용합니다.

## 설치와 실행

Python 3.12 설치를 권장합니다.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe main.py
```

설치 후에는 `CrowPack.bat`로도 실행할 수 있습니다.

## 테스트

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m pip_audit
```

## EXE와 Windows 설치본 빌드

`build_exe.bat`를 실행하면 `dist\CrowPack\CrowPack.exe`가 만들어집니다. 빌드 머신에서
생성된 EXE를 먼저 Windows Defender와 VirusTotal 등으로 검사하고, 깨끗한 가상 머신에서
압축 생성·해제와 ISO 파일 복사를 확인한 뒤 배포하세요.

Inno Setup 6을 설치한 뒤 `build_installer.bat`를 실행하면
`release\CrowPack-v1.8-Setup-x64.exe` 설치본이 만들어집니다. 설치는 현재 사용자 영역에
진행되므로 관리자 권한이 필요하지 않으며 시작 메뉴와 선택형 바탕 화면 바로가기를 제공합니다.

Microsoft Store용 MSIX는 Windows SDK의 `makeappx.exe`가 있는 환경에서 다음 명령으로 만듭니다.

```bat
build_msix.bat --makeappx "C:\path\to\x64\makeappx.exe"
```

결과는 `release\CrowPack-v1.8-Store-x64.msix`이며 Store ID는 `9NPBKL0XTKQ7`입니다.

## 보안 동작

CrowPack은 사용자 파일을 외부 서버로 전송하지 않으며 모든 압축 작업을 로컬에서 처리합니다. 자세한 내용은 [개인정보 처리방침](PRIVACY.md)을 참고하세요.

- 절대 경로, `..`, 링크, Windows 예약 파일명과 경로 충돌을 차단합니다.
- 항목 수·단일 파일·전체 해제 크기·압축률 제한으로 압축 폭탄 위험을 줄입니다.
- 아카이브의 파일명은 HTML로 실행하지 않고 텍스트로 렌더링합니다.
- 실행 파일과 스크립트는 아카이브 미리보기에서 바로 실행하지 않습니다.
- 기존 출력 아카이브는 묵시적으로 덮어쓰지 않습니다.
- ISO와 PDF 결과도 원본을 덮어쓰지 않고, 임시 파일 검증 후 최종 이름으로 이동합니다.
- 앱은 파일을 외부 서버로 전송하지 않습니다.

자세한 신고 절차와 제한은 [SECURITY.md](SECURITY.md)를 참고하세요.

## 릴리스 전 체크리스트

- 모든 테스트와 `pip-audit` 통과
- Windows 10/11 깨끗한 환경에서 EXE 스모크 테스트
- RAR 백엔드를 사용할 경우 UnRAR/WinRAR 7.23 이상 확인
- `dist` 결과물의 SHA-256 체크섬 생성
- 저장소의 GitHub 비공개 보안 신고 기능 활성화
- Git 작성자 이메일이 공개 가능한 주소인지 확인

## 저작권 및 공식 원본

© 2026 Crow Science Lab. 수정·재배포 허락, 출처 표기 및 제3자 구성요소의 이용 조건은 [NOTICE.md](NOTICE.md)를 참고하세요.

## 소스 출처 확인

도움말의 SHA-256 앞 16자리와 배포본의 CROWPACK-SOURCE.json을 공식 배포본과 대조할 수 있습니다.
소스 루트에서 `python tools/fingerprint.py`로 파일 변경을 검사합니다. 줄 끝은 LF로 통일해 계산합니다.
허가받은 변경과 NOTICE.md를 검토한 뒤 `python tools/fingerprint.py --write`로 갱신하고 EXE를 다시 빌드하세요.
이 지문은 서명이 아니므로 변조자가 함께 교체할 수 있습니다. 신뢰할 수 있는 공식 원본과 대조하세요.
