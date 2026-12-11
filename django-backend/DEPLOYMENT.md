# AWS EC2 Docker 배포

## HTTP 데모 접속

Docker Compose는 기본적으로 EC2의 80번 포트를 Nginx로 노출합니다.

```dotenv
DEBUG=False
ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0,EC2_PUBLIC_IP,your-domain.example
CSRF_TRUSTED_ORIGINS=http://EC2_PUBLIC_IP,http://localhost,http://127.0.0.1

SESSION_COOKIE_SECURE=False
CSRF_COOKIE_SECURE=False
SECURE_SSL_REDIRECT=False
GITHUB_REDIRECT_URI=http://EC2_PUBLIC_IP/accounts/github/callback/
```

HTTP에서는 위 쿠키값을 유지해야 세션과 CSRF 쿠키가 전달됩니다.
HTTPS 도메인을 연결하는 즉시 다음처럼 변경하세요.

```dotenv
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
SECURE_SSL_REDIRECT=True
CSRF_TRUSTED_ORIGINS=https://your-domain.example
GITHUB_REDIRECT_URI=https://your-domain.example/accounts/github/callback/
```

## 로컬 검증

```powershell
cd django-backend
Copy-Item .env.example .env
# .env의 SECRET_KEY와 실제 GitHub/Gemini 키를 입력
python manage.py check
docker compose config --quiet
docker compose up --build -d
docker compose ps
docker compose logs --tail=100 web nginx
```

접속 주소:
- 로컬 HTTP: `http://localhost/`
- EC2 HTTP: `http://EC2_PUBLIC_IP/`

## AWS EC2 준비

권장 사양:
- EC2 1 vCPU / 1~2 GB RAM
- Ubuntu 22.04 LTS 또는 Amazon Linux 2023
- 테스트 기간 중 사용하지 않으면 Stop
- 보안 그룹 인바운드: 22(TCP, 본인 IP), 80(TCP, 0.0.0.0/0)
- 초기에는 8000 포트를 외부에 열지 않고 Nginx의 80 포트만 사용

## 서버 설치

```bash
sudo apt-get update
sudo apt-get install -y docker.io docker-compose-v2
sudo systemctl enable --now docker
sudo usermod -aG docker $USER
# 재로그인 후 실행
```

## 배포

```bash
cd /opt
git clone <repository-url> github-ai-planner
cd github-ai-planner/django-backend
cp .env.example .env
nano .env
docker compose up --build -d
docker compose ps
docker compose logs --tail=100 web nginx
```

배포 후 확인:
- `docker compose ps`에서 web/nginx가 healthy 또는 running인지 확인
- `curl -I http://127.0.0.1/` 또는 EC2 공개 주소 접속
- `/static/` 자산이 200으로 응답하는지 확인
- `.env`의 실제 호스트/IP와 GitHub callback을 일치시키기

## GitHub OAuth 설정

GitHub OAuth App 또는 callback 설정에 다음 주소를 등록합니다.

- HTTP 데모: `http://EC2_PUBLIC_IP/accounts/github/callback/`
- HTTPS: `https://your-domain.example/accounts/github/callback/`

`GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET`, `GITHUB_REDIRECT_URI`는 `.env`에만 저장합니다.
OAuth scope는 `read:user user:email repo`입니다.

## Gemini 설정

앱 코드는 REST API를 직접 호출하며 `GEMINI_API_KEY` 환경변수를 사용합니다.
`google-genai` SDK 패키지는 현재 앱에서 사용하지 않으므로 requirements에 포함하지 않습니다.
Gemini의 무료 티어 제한과 과부하 시 재시도 횟수를 확인하세요.

## SQLite 영속화 주기

데모 목적의 SQLite 데이터는 Docker 볼륨 `sqlite-data`에 저장됩니다.
장기 운영 또는 다중 인스턴스 배포가 필요한 경우 PostgreSQL로 전환해야 합니다.

## 비용 절약

- Stop 사용 시 인스턴스 컴퓨팅 비용은 줄지만 EBS 볼륨 요금은 계속 발생할 수 있습니다.
- AWS Budgets에서 월 $20~$30 알람을 설정합니다.
- 사용 종료 후 인스턴스 종료와 불필요한 EBS/EIP를 삭제합니다.
- Gemini 무료 티어를 사용하고 반복 호출을 피합니다.
