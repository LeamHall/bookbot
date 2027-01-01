# Makefile

SHELL = /usr/bin/bash

.PHONY:test
test:
	python -m unittest

coverage: test
	coverage run -m unittest
	coverage report -m 

clean:
	find . -type f -name "*.pyc" -exec rm {} \;
	find . -type f -name "*.swp" -exec rm {} \;

all: clean coverage
	-flake8 --extend-exclude venv --ignore E221,E241,E251,E266,W391,W503
	-flake8 --max-complexity 10 bookbot.py
	-bandit -q -ll -r bookbot.py bin test
