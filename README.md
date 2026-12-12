# 📚 BookNook – AWS Cloud Consultant Capstone Project

A complete, beginner-friendly project: a small online bookstore that you run on your
laptop, push to GitHub, and then host on AWS. It covers every concept in the
*AWS Cloud Technology Consultant* certificate. **Everything is in this one README, in order.
Just follow the numbered steps from 1 to 60.**

---

## 0. What you are building (read once)

You play the **cloud consultant**. The client (BookNook, a bookstore) runs its website on one
old shop PC. You move it to AWS and explain *why* for every choice.

```
                 Internet
                    │ HTTP port 80
             ┌──────▼───────┐
             │ Security grp │  only port 80 open
             └──────┬───────┘
 ┌──────────────────┼──────────────────────────────┐
 │ VPC 10.0.0.0/16  │                              │
 │  Public subnet   ▼         IAM role (no keys)    │
 │           ┌─────────────┐ ───────┬─────────┐    │
 │           │ EC2 (Flask) │        │         │    │
 │           └──────┬──────┘        ▼         ▼    │
 │ Private subnets  │ MySQL 3306  ┌────┐   ┌─────┐ │
 │           ┌──────▼──────┐      │ S3 │   │ SNS │ │
 │           │ RDS MySQL   │      └────┘   └─────┘ │
 │           └─────────────┘                        │
 └──────────────────────────────────────────────────┘
 CloudWatch watches it · CloudFormation can rebuild it all from one file
```

| Piece | AWS service | Why this service |
|---|---|---|
| Website/app | **EC2** (t3.micro) | Simplest "lift-and-shift" of a server |
| Database | **RDS MySQL** | Managed backups and patching, no DB admin needed |
| Book cover images | **S3** (private) | Cheap, durable file storage |
| Order emails | **SNS** | Managed notifications, no mail server |
| Network | **VPC**, public + private subnets | Database hidden from the internet |
| Permissions | **IAM role** + **Security Groups** | Least privilege, no hard-coded keys |
| Monitoring | **CloudWatch** | Dashboard and alarms |
| Repeatable build | **CloudFormation** | Infrastructure as Code (DevOps) |
| Event demo (optional) | **Lambda** | Serverless reaction to S3 uploads |

**Project files**
```
booknook/
├─ README.md                  ← this guide
├─ run.bat  /  run.sh         ← one-click local start (Windows / Mac-Linux)
├─ app/                       ← Flask app (runs locally AND on AWS, same code)
│  ├─ app.py  requirements.txt  templates/  static/  tests/  .env.example
├─ infra/
│  ├─ cloudformation.yml      ← whole AWS architecture in one file
│  └─ booknook.service        ← systemd service file used on the EC2 server
└─ lambda/cover_logger.py     ← optional serverless function
```

**Time needed:** about 12–16 hours in total. **Cost:** very small if you delete everything
when finished (Part 9). Forgotten resources keep billing.

---

# PART 1 – Install the tools on your computer

**1.** Install **Python 3.10 or newer** from https://www.python.org/downloads/
   - Windows: on the first installer screen tick **"Add python.exe to PATH"**, then Install.
   - Check: open a terminal and run `python --version` (Mac/Linux: `python3 --version`).

**2.** Install **Git** from https://git-scm.com/downloads (accept the default options).
   - Check: `git --version`.

**3.** Install **Visual Studio Code** from https://code.visualstudio.com/.

**4.** In VS Code, open the **Extensions** panel (left sidebar, four-squares icon, or `Ctrl+Shift+X`)
   and install:
   - **Python** (by Microsoft)
   - **YAML** (by Red Hat) – helps when reading the CloudFormation file
   - **GitHub Pull Requests** (optional, makes GitHub sign-in easier)

**5.** Create a free **GitHub** account at https://github.com/signup (if you don't have one).
   Remember your username – you will use it later.

**6.** Create a free **AWS** account at https://aws.amazon.com/ (a card is required even for free tier).

---

# PART 2 – Open the project in VS Code and run it locally

Running it on your own computer first is free and fixes mistakes cheaply.

**7.** Extract `booknook.zip` somewhere easy, e.g. `C:\Users\<you>\booknook` or `~/booknook`.
   Make sure you extract it to a **normal folder**, not run it from inside the zip.

**8.** In VS Code: **File → Open Folder…** → select the `booknook` folder → *Yes, I trust the authors*.

**9.** Open VS Code's terminal: **Terminal → New Terminal** (`Ctrl+` ` ).

**10.** Quickest start: run the start script.
   - Windows: double-click `run.bat` in File Explorer, **or** in the VS Code terminal run `.\run.bat`
   - Mac/Linux: `./run.sh`

   Open **http://localhost:5000**. You should see 3 sample books. Try:
   - Order a book (name + email) → stock goes down.
   - **Add book** → add a book (with or without an image).
   - **Orders** page, and also http://localhost:5000/api/books and http://localhost:5000/health.

   Stop the server with `Ctrl+C` in the terminal.

**11.** *(Learning version of step 10 – do this once so you understand it.)* In the terminal:
```bash
cd app
python -m venv venv
# activate it:
#   Windows PowerShell:  venv\Scripts\Activate.ps1
#   Windows cmd:         venv\Scripts\activate.bat
#   Mac/Linux:           source venv/bin/activate
pip install -r requirements.txt
python app.py
```
   Why a virtual environment ("venv")? It keeps this project's libraries separate from others.
   *If PowerShell says "running scripts is disabled", run once:*
   `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` and try again.

   Then tell VS Code to use it: press `Ctrl+Shift+P` → **Python: Select Interpreter** → choose the one inside `app/venv`.

**12.** Run the automated tests (in the activated venv, inside `app/`):
```bash
pytest tests
```
   You should see `7 passed`. Tests prove the ordering, validation, API and file-upload rules work.

**13.** Read `app/app.py` once. Notice that the database, S3 bucket and SNS topic come from
   **environment variables** (`DATABASE_URL`, `S3_BUCKET`, `SNS_TOPIC_ARN`). With nothing set it uses
   SQLite and local files; on AWS you only set those variables, and the **same code** runs.
   No passwords or keys are ever written in code – a key security habit.

---

# PART 3 – Put the project on GitHub (using VS Code)

You need this because the AWS server downloads your app from GitHub, and it becomes your
portfolio piece.

**14.** Go to https://github.com/new and create a repository:
   - Name: `booknook`
   - Visibility: **Public** (so the AWS server can download it without a login)
   - **Do not** tick "Add a README", .gitignore or license (the project already has them).
   - Click **Create repository**. Keep the page open – it shows your repo URL:
     `https://github.com/YOUR-USERNAME/booknook.git`

**15.** Tell Git who you are (only once per computer). In the VS Code terminal:
```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```
   (Use the same email as your GitHub account.)

**16.** Check nothing secret will be uploaded: the `.gitignore` file already excludes `.env`,
   databases, `venv/` and uploads. Make sure there is **no** file with real passwords in the folder.

**17.** In the terminal, from the **project root** (the `booknook` folder, not `app/`):
```bash
cd ..          # only if you are still inside app/
git init
git add .
git commit -m "BookNook initial commit"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/booknook.git
git push -u origin main
```
   - A browser window opens asking you to sign in to GitHub – approve it (this is Git Credential Manager).
   - *VS Code alternative:* **Source Control** icon (left sidebar) → **Initialize Repository** → type a
     message → **Commit** → **Publish Branch**, and sign in to GitHub when asked.

**18.** Refresh your GitHub repo page. You should see `app/`, `infra/`, `README.md`, etc.
   Click `app/app.py` to confirm it is there.

**19.** Whenever you change a file later, upload with:
```bash
git add .
git commit -m "describe your change"
git push
```

---

# PART 4 – Secure your AWS account (do this before creating anything)

**20.** Sign in at https://console.aws.amazon.com/ as the **root user** (the email you registered with).

**21.** Turn on **MFA for root**: top-right account name → **Security credentials** →
   **Multi-factor authentication → Assign MFA device** → use an authenticator app on your phone.

**22.** Create a **budget alarm**: search **Billing and Cost Management → Budgets → Create budget** →
   *Use a template* → **Zero spend budget** (or Monthly cost budget of about ₹500) → enter your email.
   Why: it warns you before surprise bills.

**23.** Create a daily-use admin user: search **IAM → Users → Create user**:
   - Name `booknook-admin`, tick **Provide user access to the AWS Management Console**.
   - Permissions → **Attach policies directly** → tick **AdministratorAccess**.
   - Finish, then open that user → **Security credentials → Assign MFA device**.
   - Sign out of root. From now on sign in with this IAM user (use the account sign-in URL shown on the IAM dashboard).
   Why: root is all-powerful; daily work should use a limited, MFA-protected identity.

**24.** In the top-right region selector choose **Asia Pacific (Mumbai) ap-south-1**.
   Stay in this region for everything (closest to India = lowest delay). If you can't see your
   resources later, check you are in the same region.

---

# PART 5 – FASTEST WAY LIVE: deploy everything with CloudFormation

This builds the entire architecture from `infra/cloudformation.yml` in one go (about 15–20 minutes).
Do this **or** the manual build in Part 6 (manual is for deeper learning; you can do both –
delete the first before starting the second).

**25.** Confirm your code is on GitHub and the repo is **Public** (Part 3).

**26.** In the AWS console search **CloudFormation → Create stack → With new resources (standard)**.

**27.** Choose **Upload a template file → Choose file** → select `infra/cloudformation.yml` → **Next**.

**28.** Stack name: `booknook`. Fill the parameters:
   - **GitRepoUrl** = `https://github.com/YOUR-USERNAME/booknook.git`
   - **DBPassword** = 8–30 letters and digits only (no symbols). Save it in a password manager.
   - **AlertEmail** = your email address.
   - **LatestAmiId** = leave the default.

**29.** Click **Next → Next**. At the bottom, tick **"I acknowledge that AWS CloudFormation might create IAM resources"** → **Submit**.

**30.** Open the **Events** tab and wait until the stack shows **CREATE_COMPLETE** (the database takes ~10 minutes).
   - If it shows **ROLLBACK**, open **Events**, find the first red `CREATE_FAILED` line and read the reason
     (usual causes: wrong/private GitHub URL, password with symbols, not enough permission).
     Delete the failed stack and try again.

**31.** Check your email and click **Confirm subscription** in the message from AWS Notifications.
   Without this, order emails will not arrive.

**32.** Open the stack's **Outputs** tab, copy **WebsiteURL**, and open it in the browser. Wait ~3–5 more
   minutes if the page is not ready (the server is still installing the app). Use **http**, not https.

**33.** Test it: order a book, add a book with a cover image, open `/orders`, `/api/books`, `/health`.
   Check your email for the order notification. Take screenshots for your report.

**34.** Monitoring: **CloudWatch → All metrics** or **EC2 → your instance → Monitoring** tab to see CPU.
   The template already created a CPU alarm that notifies your email.

**35.** Server access if you need to debug: **EC2 → Instances → booknook-web → Connect → Session Manager → Connect**
   (no SSH keys needed). Useful commands:
   `sudo systemctl status booknook` and `sudo journalctl -u booknook -n 50`.

> After taking all your screenshots, jump to **Part 9** to delete everything. Don't leave it running.

---

# PART 6 – (Optional, deeper learning) Build the same thing by hand in the console

Do this to *understand* each service. Delete the CloudFormation stack from Part 5 first.
Tip: name everything `booknook-…` so it is easy to find and delete.

### 6A. Network
**36.** **VPC → Create VPC → "VPC and more"**: name `booknook`, IPv4 `10.0.0.0/16`, **2** AZs,
   **2** public subnets, **2** private subnets, NAT gateways **None** (NAT costs money), VPC endpoints **None**.
   *Why:* a VPC is your private network; two AZs are required for the database and give resilience.

**37.** **EC2 → Security Groups → Create** (VPC = `booknook`):
   - `booknook-web-sg`: inbound **HTTP 80** from `0.0.0.0/0`. No SSH.
   - `booknook-db-sg`: inbound **MySQL/Aurora 3306**, source = **the group `booknook-web-sg`**.
   *Why:* only the web server may reach the database (least privilege).

### 6B. Database
**38.** **RDS → Create database → Standard create → MySQL**; template **Free tier** (or Dev/Test);
   identifier `booknook-db`; master user `admin` + a password (letters/digits); class **db.t3.micro**;
   storage 20 GB; VPC `booknook`; **Public access: No**; security group `booknook-db-sg`;
   *Additional configuration → Initial database name* = `booknook`; Multi-AZ off.
   Wait for status **Available**, then copy the **Endpoint**.

### 6C. IAM role and server
**39.** **IAM → Roles → Create role → AWS service → EC2** → attach `AmazonSSMManagedInstanceCore`
   and `CloudWatchAgentServerPolicy` → name `booknook-web-role`.

**40.** **EC2 → Launch instance**: name `booknook-web`; **Amazon Linux 2023**; **t3.micro**;
   key pair **Proceed without a key pair**; network = VPC `booknook`, a **public** subnet, auto-assign public IP **Enable**,
   security group `booknook-web-sg`; Advanced details → IAM instance profile `booknook-web-role`.

### 6D. Install the app on the server
**41.** **EC2 → select instance → Connect → Session Manager → Connect** (wait a few minutes if the option is greyed out). Run:
```bash
sudo dnf install -y git python3-pip
cd /home/ec2-user
sudo -u ec2-user git clone https://github.com/YOUR-USERNAME/booknook.git
sudo -u ec2-user python3 -m venv booknook/venv
sudo -u ec2-user booknook/venv/bin/pip install -r booknook/app/requirements.txt

sudo tee /etc/booknook.env >/dev/null <<'EOF'
DATABASE_URL=mysql+pymysql://admin:YOURPASSWORD@YOUR-RDS-ENDPOINT:3306/booknook
AWS_REGION=ap-south-1
SECRET_KEY=type-a-long-random-string
EOF
sudo chmod 600 /etc/booknook.env

sudo cp booknook/infra/booknook.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now booknook
curl localhost/health
```
   Expect `{"books":3,"status":"ok"}`. Then open `http://<Public IPv4 DNS of the instance>` (http, not https).
   *Why gunicorn + systemd:* `python app.py` is a dev server that stops when you close the terminal; systemd keeps the real server running and restarts it.

### 6E. S3, SNS, permissions
**42.** **S3 → Create bucket**: name `booknook-covers-<initials>-<random digits>` (must be globally unique), Mumbai,
   **Block all public access = ON**. *Why:* images are shown through temporary signed links created by the app.

**43.** **SNS → Topics → Create topic → Standard** `booknook-orders` → **Create subscription → Email** → your address →
   confirm the email. Copy the topic **ARN**.

**44.** **IAM → Roles → booknook-web-role → Add permissions → Create inline policy → JSON**:
```json
{
  "Version": "2012-10-17",
  "Statement": [
    { "Effect": "Allow", "Action": ["s3:PutObject", "s3:GetObject"],
      "Resource": "arn:aws:s3:::YOUR-BUCKET-NAME/*" },
    { "Effect": "Allow", "Action": "sns:Publish", "Resource": "YOUR-SNS-TOPIC-ARN" }
  ]
}
```
   Name it `booknook-app-access`. *Why:* the server can touch only this bucket and topic.

**45.** In Session Manager: `sudo nano /etc/booknook.env`, add two lines
   `S3_BUCKET=YOUR-BUCKET-NAME` and `SNS_TOPIC_ARN=YOUR-SNS-TOPIC-ARN`
   (save with `Ctrl+O`, `Enter`, exit `Ctrl+X`), then `sudo systemctl restart booknook`.
   Test an image upload and an order → image shows, email arrives.

### 6F. Monitoring and backups
**46.** **CloudWatch → Dashboards → Create** `booknook` → add EC2 `CPUUtilization`, RDS `DatabaseConnections`, RDS `FreeStorageSpace`.
   **Alarms → Create alarm** on EC2 `CPUUtilization` > 70% for 2 periods of 5 min → notify the SNS topic.

**47.** **RDS → booknook-db → Modify →** backup retention 1–7 days; also **Actions → Take snapshot** once.

### 6G. Stretch goals (optional)
**48.** **Lambda:** Lambda → Create function (Python 3.12) `booknook-cover-logger` → paste `lambda/cover_logger.py` → Deploy →
   Add trigger → S3 → your bucket → *All object create events*, prefix `covers/`. Upload a cover, then see the log in
   CloudWatch Logs `/aws/lambda/booknook-cover-logger`.

**49.** **Load balancer + Auto Scaling** (costs money – delete the same day): create an AMI from the instance →
   Launch template → Target group (health check path `/health`) → Application Load Balancer (both public subnets)
   → Auto Scaling group (min 1, desired 2, max 3, target CPU 50%). Open the ALB DNS name; terminate one instance and
   watch it recreate itself. *Why:* removes the single point of failure.

---

# PART 7 – Well-Architected review, cost estimate and report

**50. Well-Architected review.** Fill this table in your own words (starter answers shown):

| Pillar | What you did | Gap → improvement |
|---|---|---|
| Operational excellence | CloudFormation, Git, CloudWatch alarm | Add CI/CD (CodePipeline / GitHub Actions) |
| Security | Private DB and bucket, IAM role, least-privilege SGs, encryption, no SSH, no keys in code | HTTPS (ACM + load balancer), WAF, Secrets Manager for the DB password |
| Reliability | RDS backups, service auto-restart | Single AZ → Multi-AZ RDS + ALB + Auto Scaling |
| Performance efficiency | Right-sized t3.micro, S3 for files | CloudFront CDN, read replica / caching |
| Cost optimisation | Small sizes, budget alarm, no NAT gateway | Savings Plans for steady use |
| Sustainability | Small instances, delete when idle | Graviton instances, serverless where possible |

   Optional: AWS console → **Well-Architected Tool** → define a workload → answer the questions for an official report.

**51. Cost estimate.** Open https://calculator.aws → Create estimate → region Mumbai: 1× EC2 t3.micro, 1× RDS MySQL db.t3.micro 20 GB,
   S3 1 GB, SNS 100 emails, CloudWatch basic. Screenshot the monthly total and compare with the client's budget.
   Also estimate a "production version" (Multi-AZ RDS + load balancer) to show the trade-off.

**52. Write the report** (3–6 pages, export to PDF) using the outline in **Appendix B**. Include your diagram and screenshots.

---

# PART 8 – Publish your portfolio

**53.** Copy your report PDF, diagram image and screenshots into a new folder `report/` in the project, then:
```bash
git add .
git commit -m "Add report and screenshots"
git push
```

**54.** On GitHub, open the repo → **About (gear icon)** → add a description and topics: `aws`, `cloudformation`, `flask`, `cloud-consultant`.

**55.** Record a 3–5 minute screen video (Windows: `Win+G`, or OBS Studio): architecture diagram → live site → console tour → deleting the stack.

**56.** Add it to your resume/LinkedIn:
   *"Designed and deployed a 3-tier web application on AWS (VPC, EC2, RDS, S3, SNS, IAM, CloudWatch) for a retail client; automated it with CloudFormation, secured it with least-privilege IAM and private subnets, and delivered a Well-Architected review and cost analysis."*

---

# PART 9 – CLEAN UP (do not skip – this stops billing)

**57. If you used CloudFormation (Part 5):**
   1. **S3** → open the stack's bucket (name is in the stack **Outputs**) → **Empty** it (a non-empty bucket blocks stack deletion).
   2. **CloudFormation → stack booknook → Delete** → wait for **DELETE_COMPLETE**.

**58. If you built by hand (Part 6)** delete in this order:
   1. EC2: Auto Scaling groups → Load balancers → Target groups → Launch templates
   2. EC2: terminate `booknook-web`; deregister AMIs; delete snapshots
   3. RDS: delete `booknook-db` (untick final snapshot, tick the acknowledgement); delete leftover snapshots
   4. S3: **Empty** the bucket, then **Delete** it
   5. SNS topic and subscriptions; Lambda function; CloudWatch alarms, dashboards, log groups
   6. VPC: delete the `booknook` VPC (removes subnets, gateway, route tables), then any leftover security groups
   7. IAM: delete role `booknook-web-role`
   8. EC2: release any **Elastic IPs**

**59.** Check **EC2, RDS, S3, VPC** pages in the **Mumbai** region are empty, and open **Billing → Bills** the next day to confirm nothing is still charging.

**60.** Keep your Budget alarm on. Done! 🎉

---

# Troubleshooting

| Problem | Fix |
|---|---|
| `python` not found (Windows) | Reinstall Python and tick **Add to PATH**; reopen VS Code |
| PowerShell won't activate venv | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `git push` asks for a password and fails | GitHub no longer accepts account passwords; sign in through the browser prompt, or use VS Code's **Publish Branch** |
| Stack `ROLLBACK` | **Events** tab → first red line; check GitHub URL is public, password has only letters/digits |
| Website not loading after stack done | Wait 3–5 more minutes; use `http://`; check `sudo journalctl -u booknook -n 50` in Session Manager |
| `Can't connect to MySQL` | DB security group must allow port 3306 **from the web security group**; check endpoint/password in `/etc/booknook.env` |
| No order email | Confirm the SNS subscription email; check spam |
| Image upload fails on AWS | Bucket name in `/etc/booknook.env` and IAM policy must match; restart the service |
| Can't find resources | Check you are in **Mumbai (ap-south-1)** |
| Stack won't delete | Empty the S3 bucket first |

---

# Appendix A – Skills map (certificate concept → where used)

| Concept | Where |
|---|---|
| Cloud basics, regions/AZs | Steps 24, 36 |
| Consulting, requirements, soft skills | Appendix B, Step 52 |
| Networking (VPC, subnets, security groups) | Steps 36–37 |
| Compute (EC2), databases (RDS) | Steps 38, 40–41 |
| Storage (S3), messaging (SNS) | Steps 42–43 |
| Security and IAM | Steps 21–23, 39, 44 |
| APIs / microservice thinking | `/api/books`, `/health`, Lambda step 48 |
| DevOps, automation, IaC, Git | Parts 3 and 5 |
| Monitoring and operations | Step 46 |
| Well-Architected capstone | Step 50 |
| Project management / SDLC | Appendix B plan |

# Appendix B – Consulting templates

**B1. Client brief and requirements**
- Client: BookNook (small bookstore). Consultant: *your name*. Date: ____.
- As-is: one shop PC runs website + database; no backups; no online orders.
- Business goals: 1) ____ 2) ____

| ID | Type | Requirement | Priority |
|---|---|---|---|
| R1 | Availability | Website reachable 24/7 | High |
| R2 | Security | Customer names/emails not exposed | High |
| R3 | Cost | Under ₹____ per month | High |
| R4 | Functional | Owner emailed on every order | Medium |
| R5 | Data | Book covers never lost | Medium |

- Assumptions/constraints: small team, no IT staff, region India. Success criteria: ____.

**B2. Service decision log**

| Decision | Options | Chosen | Why | Trade-off |
|---|---|---|---|---|
| Compute | EC2 / Lambda / Elastic Beanstalk | EC2 | Simple lift-and-shift | You patch the OS |
| Database | RDS / MySQL on EC2 / DynamoDB | RDS | Managed backups, patching | Cost vs self-managed |
| Images | S3 / server disk | S3 | Durable, cheap, private | Needs signed URLs |
| Notifications | SNS / own mail server / SES | SNS | Simple, managed | Plain-text emails |
| Server access | SSH keys / Session Manager | Session Manager | No open port 22 | Needs IAM role |

**B3. Final report outline**
1. Executive summary (½ page, plain language for the owner)
2. Client problem and requirements (B1)
3. Proposed architecture (diagram + one paragraph per service)
4. Security approach (isolation, IAM, encryption, backups)
5. Implementation summary (what you built, with screenshots)
6. Automation (CloudFormation, Git; rebuild in ~15 minutes)
7. Cost (calculator screenshot, monthly estimate, how to reduce)
8. Well-Architected findings (Step 50 table)
9. Risks and next steps (HTTPS, Multi-AZ, CI/CD, CloudFront, Secrets Manager)
10. Appendix (decision log, test results, clean-up proof)

**B4. Project plan (SDLC)**

| Phase | Steps | Deliverable |
|---|---|---|
| Requirements and design | B1, Step 0 diagram | Brief + diagram |
| Build | Parts 2–6 | Working site on AWS |
| Test | Steps 12, 33, 45 | Upload, order, email, alarm verified |
| Deploy and automate | Part 5 | CloudFormation stack |
| Review and handover | Parts 7–8 | Report, repo, video |
| Close-out | Part 9 | All resources deleted |

Risks: unexpected cost → budget alarm, delete the same week; lost password → password manager; service errors → CloudFormation Events / `journalctl`.
