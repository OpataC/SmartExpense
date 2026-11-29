#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate
python manage.py shell -c "from smartexpense.models import Category; [Category.objects.get_or_create(name=c) for c in ['Food & Dining', 'Transport & Fuel', 'Utilities & Bills', 'Rent & Housing', 'Shopping & Personal', 'Health & Medical', 'Entertainment', 'Other']]"
