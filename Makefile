.PHONY: install run build clean

install:
	pip install -r requirements.txt

run:
	python3 main.py

build:
	sh build.sh

clean:
	rm -rf build/ dist/ *.spec __pycache__/
