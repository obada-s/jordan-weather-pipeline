# 🌦️ Jordan Weather Pipeline

A real-time data engineering pipeline for monitoring weather conditions in Jordanian cities using OpenWeatherMap API and Apache Airflow.

## 📊 Project Overview

This project extracts, transforms, and loads weather data for major Jordanian cities on a daily basis.

## 🚀 Features

- ✅ **Real-time Data Extraction** from OpenWeatherMap API
- ✅ **Data Transformation & Validation** using Pandas
- ✅ **Automated Scheduling** with Apache Airflow
- ✅ **PostgreSQL Database Storage**
- ✅ **Monitoring & Logging**

## 🏗️ Architecture

```plaintext
OpenWeatherMap API → Extraction → Transformation → Loading → PostgreSQL
                         ↓
                    Apache Airflow (Orchestration)
```
## 📁 Project Structure

jordan-weather-pipeline/
├── src/           # Source code
├── dags/          # Airflow DAGs
├── config/        # Configuration files
├── tests/         # Test cases
└── data/          # Data storage