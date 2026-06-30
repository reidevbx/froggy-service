ps:
	docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Ports}}\t{{.Status}}'

flake8:
	docker exec -it backend flake8 --exclude=migrations --ignore=E121,E226,E402,E501,F401,W503 ./
