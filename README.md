# 🔴 Recon Framework – Attack Surface Mapper

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Docker](https://img.shields.io/badge/Docker-Ready-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Active-success)
![Security](https://img.shields.io/badge/Domain-Cybersecurity-red)

A modular, high-performance reconnaissance tool designed for security testing and attack surface discovery.

---

## 🚀 Overview

Recon Framework automates the initial phase of penetration testing by performing:

* Subdomain enumeration
* Live host detection
* Port scanning & service detection
* Directory & file discovery (threaded)
* JSON report generation
* Web dashboard visualization

---

## 🧠 Features

* ⚡ **Fast multi-threaded directory fuzzing**
* 🌐 **Subdomain enumeration**
* 🔎 **Port scanning with service/version detection**
* 📂 **Smart file & directory discovery (extensions supported)**
* 📊 **JSON reporting system**
* 🖥️ **Web dashboard (Flask-based)**
* 🐳 **Dockerized deployment**
* 🎯 **Clean CLI interface with arguments**

---

## 🏗️ Project Structure

```
recon-framework/
│
├── dashboard/
│   └── app.py
├── recon/
│   ├── dir_fuzzer.py
│   ├── port_scanner.py
│   └── subdomain_enum.py
├── report/
│   └── report_generator.py
├── wordlists/
│   ├── dir_wordlist.txt
│   └── subdomains.txt
├── reports/
├── main.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

---

## ⚙️ Installation

### 1️⃣ Clone the repository

```
git clone https://github.com/Rishiy4/Recon-Framework.git
cd recon-framework
```

---

### 2️⃣ Create virtual environment

```
python -m venv venv
source venv/bin/activate
```

---

### 3️⃣ Install dependencies

```
pip install -r requirements.txt
```

---

## 🚀 Usage

### Basic scan

```
python main.py example.com
```

---

### Advanced usage

```
python main.py example.com --threads 50 --wordlist wordlists/dir_wordlist.txt
```

---

## 📊 Dashboard

Start the dashboard:

```
python dashboard/app.py
```

Open in browser:

```
http://localhost:5001
```

---

## 🐳 Docker Usage

### Build & run

```
docker compose build
docker compose up
```

Then open:

```
http://localhost:5001
```

---

## 📁 Output (Reports)

Reports are saved in:

```
reports/
```

Example:

```json
{
  "target": "example.com",
  "ports": {...},
  "directories": {...}
}
```

---

## 🔧 Technologies Used

* Python
* Flask
* Requests
* Scapy / Networking concepts
* Nmap (via python-nmap)
* Rich (CLI UI)
* Docker

---

## ⚠️ Disclaimer

This tool is intended for **educational and authorized security testing purposes only**.
Do not use it against systems without proper permission.

---

## 📌 Future Improvements

* Live scan trigger from dashboard
* HTML report export
* Technology detection
* Authentication system
* Distributed scanning

---

## 👨‍💻 Author

Developed by Rishi

---

## ⭐ Support

If you like this project, consider giving it a star ⭐ on GitHub.
