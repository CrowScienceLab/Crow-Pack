# CrowPack 1.8 검증 기록

2026-12-16 · Windows x64 · Python 3.12 · PyInstaller 6.22.3

| 검사 | 결과 |
|---|---|
| unittest | 83건 통과 |
| Ruff, pip check, pip-audit | 통과. 로컬 개발 프로젝트를 제외한 의존성에서 알려진 취약점 미검출 |
| 실제 Qt 화면 | 홈, 설정, 드래그, 도구 WebChannel 회귀 테스트 통과 |
| 레이아웃 | 3개 창 크기 × 2개 언어 × 3개 테마 × 12개 화면 × 배율 2종, 432건 통과 |
| 압축 및 해제 | ZIP, 7Z, TAR, TAR.GZ, TAR.BZ2, TAR.XZ, TAR.ZST 한글 폴더와 하위 파일 내용 일치 |
| 실행 파일 | 제품 버전 1.8, 파일 버전 1.8.0.0, 내장 시작 검사 ui_ready=true |
| GitHub 설치 파일 | Inno Setup 컴파일 성공. 1.8.0.0, x64, Authenticode 미서명 |
| Microsoft Store | MakeAppx pack 및 unpack 성공. 170231F2.CrowPack, 1.8.0.0 x64, 제출용 미서명 |
| 패키지 내용 | SDK로 해제한 MSIX와 빌드 폴더 3,126개 파일 SHA-256 일치. PRI에 StoreAssets 85개 경로 확인 |
| 출처 | 소스 ZIP 지문 대상 23개 파일 일치. 포터블 및 소스 ZIP CRC 통과. 1.7 배포 파일 4개 보존 |

빌드 중 PyInstaller의 일부 선택 모듈 관련 경고와 MakePri의 빈 packaging 항목 경고가 있었습니다. chardet mypyc 확장 12개, Zstandard 확장과 WinRT Store 테이블, PRI 아이콘 경로를 확인했습니다. 빌드된 앱의 시작 테스트를 통과했습니다.

기존 설치 환경을 변경하지 않았습니다. 실제 설치 및 덮어쓰기 업그레이드, Microsoft Store 인증·게시와 게시 후 업데이트는 미검증입니다. ZIP 복구는 중앙 디렉터리가 남아 있는 경우를 대상으로 합니다. 복원 절차와 기능별 범위는 [사용 안내](RELEASE-1.8.md)를 참고하세요.

## 배포 파일 SHA-256

```text
71d88168156fd22f4584169c309f303b8bcff9c639c174301593e000385b4211  CrowPack-v1.8-Portable-x64.zip
89df58fb4998ffa25c31b41ff1de14798333724049fb58f46d45a4b5a8d9565a  CrowPack-v1.8-Setup-x64.exe
20b7bcb691d08715dbda383e6dd6f41918acbbb77c365b620136252bbdf6360e  CrowPack-v1.8-Source.zip
8acef789141e92d01aa08212097238251ca854e95a5ed1c2a12aa0f7f90e52d1  CrowPack-v1.8-Store-x64.msix
```
