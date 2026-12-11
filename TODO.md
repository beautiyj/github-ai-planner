# TODO — 급한 부분/배포 후 보류 항목

## P0 — 배포 안정화 전 보류
- [ ] 실제 Gemini API 과부하(503/429) 원인 확인 및 할당량 검증
- [ ] 실제 GitHub OAuth 콜백을 AWS 도메인/IP 기준으로 재등록
- [ ] 신규 GitHub 저장소 생성 권한(scope) 및 생성 API 실호출 검증
- [ ] 실제 로그인 → 기존 저장소 선택 → AI 계획 생성 → 저장 → 조회 E2E 테스트

## P1 — 배포 완료 후 진행
- [ ] SQLite에서 운영용 PostgreSQL로 전환 검토
- [ ] HTTPS(도메인, Let's Encrypt 또는 Load Balancer) 구성
- [ ] Docker 로그/헬스체크 모니터링 구성
- [ ] AWS Budgets 월 한도 알람 설정
- [ ] GitHub/Gemini 키 회전 및 배포 비밀값 관리 정리

## P2 — 기능 고도화
- [ ] Gemini 재시도 횟수와 무료 티어 RPM/RPD 기반 호출 제한 최적화
- [ ] 저장소 생성/선택 화면 UX와 실패 메시지 개선
- [ ] README/commit 요약 프롬프트 크기 최적화
- [ ] 게스트/로그인 세션 전환 시나리오 테스트 자동화
- [ ] 계획 생성/수정/권한 테스트 코드 추가

## Docker 배포 기반 작업
- [x] Dockerfile 및 docker-compose 기본 구성
- [x] Gunicorn/Nginx 정적 파일 프록시 구성
- [x] MySQL 8.0 서비스, utf8mb4 및 데이터 볼륨 구성
- [x] HTTP/HTTPS 쿠키 및 CSRF 환경변수 분리
- [x] ALLOWED_HOSTS/CSRF trusted origins 배포 안내 보강
- [x] Gemini REST 호출 방식과 requirements 일치화
- [ ] 실제 EC2 인스턴스에서 MySQL 빌드/마이그레이션/기동 검증
- [ ] EC2 스왑 설정 및 메모리 상태 확인
- [ ] MySQL mysqldump 백업 및 복원 테스트
