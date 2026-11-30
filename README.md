# IPB — Intelligent Pill Butler（智藥管家）

**Coding 101 University Programming Contest 2024 — Silver Award & Popularity Award**  
**Sustainable Smart Innovation Hackathon — 3rd Place**

A smart pillbox for people on long-term medication. IPB sorts and dispenses pills automatically, reminds the user by voice when it is time to take them, and lets caregivers check on a web dashboard whether each dose was actually taken.

▶ **Demo video:** https://youtu.be/XBxOqpzMrxI

> Code from the competition prototype, collected from the team organization [coding101-Bioentry](https://github.com/coding101-Bioentry). API keys and database credentials were removed; set `OPENAI_API_KEY` / `SERPAPI_API_KEY` and `MONGO_URL` in your environment to run it.

| Folder | What |
|---|---|
| [`voice-assistant/`](voice-assistant) | Python voice assistant, dose reminders, Arduino motor control, pill-image model (`my_model.keras`), demo persona and prescription data |
| [`medapp/`](medapp) | MedApp caregiver web app: React client (`client/`) and Express + MongoDB API (`api/`) |

## Why

Taiwan's population is ageing and many older adults manage several chronic prescriptions at once. Missed or wrong doses are common, and caregivers have to plan their own day around someone else's medication schedule. IPB tries to take the sorting, reminding and checking off their hands.

## How it works

```mermaid
flowchart LR
    A[Pills poured in] --> B[Weight sensor detects one pill]
    B --> C[Camera + neural network<br/>identify the pill]
    C --> D[Motor routes it to<br/>its storage bin]
    D --> E[At dose time:<br/>dispense motor releases pills]
    E --> F[Weight sensor logs<br/>whether the dose was taken]
    F --> G[MedApp web dashboard<br/>for caregivers]
    H[Voice assistant] -->|reminds & answers questions| E
```

**1. Automatic sorting and dispensing (hardware)**
- One pill at a time lands on a weight platform; the weight trigger fires a camera, and a neural network classifies the pill from the image.
- A push motor steers each pill into its own storage bin.
- At each scheduled time a dispensing motor releases the right pills; a second weight sensor records whether they were picked up, so the system knows if a dose was missed.

**2. Voice assistant**
- Answers questions in Mandarin about dose times, side effects and daily small talk, using the OpenAI API (with SerpAPI for look-ups).
- Gives spoken reminders at dose time and triggers the Arduino-driven dispensing motor.
- Designed for older users who find reading on screens difficult.

**3. MedApp (caregiver web app)**
- React front end; Express + MongoDB back end; login with JWT stored in a cookie.
- Shows active prescriptions, what should be taken at each time slot, and which doses have or have not been taken today.

## Team

Six-person cross-disciplinary team; I led the team and worked on the MedApp web system.

**Stack:** Python · neural-network image classification · Arduino · OpenAI API · React · Express · MongoDB
