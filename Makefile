.PHONY: doctor init plan run serve test docker docker-build console

doctor:
	python -m codeweave.cli.main doctor

init:
	python -m codeweave.cli.main init

plan:
	python -m codeweave.cli.main plan "$(REQ)"

run:
	python -m codeweave.cli.main run "$(REQ)" --provider $(PROVIDER) --agents $(AGENTS)

serve:
	python -m codeweave.cli.main serve --host 0.0.0.0 --port 8000

test:
	python -m pytest tests -q

docker-build:
	docker build -t codeweave:latest .

docker: docker-build
	docker run --rm -p 8000:8000 codeweave:latest

console:
	cd console && npm install && npm run dev
