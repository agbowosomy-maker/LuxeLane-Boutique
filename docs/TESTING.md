# LuxeLane Boutique – Testing Guide

## 1. Overview

LuxeLane uses automated tests to verify its backend,
frontend, customer journeys and administrative features.

## 2. Backend tests

From the backend directory:

```bash
python manage.py check
python manage.py test
coverage run manage.py test
coverage report
coverage html