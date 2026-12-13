# Backend–Frontend приложение в Kubernetes

Учебный проект по развёртыванию приложения из двух частей в Kubernetes. Frontend принимает внешний HTTP-запрос и передаёт его backend. Backend отвечает текстом с именем pod, который обработал запрос. Deployment поддерживает три реплики backend и две реплики frontend.

## Схема работы

```text
Браузер
  │ HTTP :30080
  ▼
Service frontend (NodePort)
  │
  ▼
Frontend Deployment (2 pod)
  │ HTTP http://backend:8080
  ▼
Service backend (ClusterIP)
  │
  ▼
Backend Deployment (3 pod)
```

Frontend имеет внешний порт NodePort `30080`. В локальном Minikube на Windows команда `minikube service frontend --url` открывает временный туннель и печатает URL для проверки. Backend доступен только внутри кластера по DNS-имени `backend` и порту `8080`.

## Состав проекта

- `backend/` — приложение backend и Dockerfile.
- `frontend/` — приложение frontend и Dockerfile.
- `k8s/backend-deployment.yaml` — Deployment backend с тремя репликами.
- `k8s/backend-service.yaml` — внутренний Service типа `ClusterIP`.
- `k8s/frontend-deployment.yaml` — Deployment frontend с двумя репликами.
- `k8s/frontend-service.yaml` — внешний Service типа `NodePort`.

## Требования

- Docker Desktop запущен.
- Установлены Minikube и kubectl.
- Команды запускаются из корня репозитория в Windows `cmd`.

## Запуск

Запустите локальный Kubernetes-кластер:

```cmd
minikube start --driver=docker
```

Соберите образы и загрузите их в Minikube:

```cmd
docker build -t backend:1.0.0 .\backend
docker build -t frontend:1.0.0 .\frontend
minikube image load backend:1.0.0
minikube image load frontend:1.0.0
```

Создайте Kubernetes Deployment и Service:

```cmd
kubectl apply -f .\k8s\backend-deployment.yaml
kubectl apply -f .\k8s\backend-service.yaml
kubectl apply -f .\k8s\frontend-deployment.yaml
kubectl apply -f .\k8s\frontend-service.yaml
```

Дождитесь готовности приложений:

```cmd
kubectl rollout status deployment/backend
kubectl rollout status deployment/frontend
```

## Проверка

Посмотрите состояние Deployment, pod и Service:

```cmd
kubectl get deployments,pods,services
```

Ожидаемый результат: у backend готово `3/3` реплики, у frontend `2/2`, pod имеют статус `Running`. У Service `backend` тип `ClusterIP`, у Service `frontend` тип `NodePort` и отображается порт `80:30080`.

Убедитесь, что внутренний Service backend направляет запросы на три pod:

```cmd
kubectl get endpoints backend
```

Откройте внешний адрес frontend. Команду нужно оставить запущенной, пока проверяете URL в браузере:

```cmd
minikube service frontend --url
```

Скопируйте напечатанный URL в браузер. Приложение должно вернуть ответ вида:

```text
Hello from backend pod backend-xxxxxxxxxx-xxxxx
```

Проверка `kubectl get endpoints backend` ниже показывает, что внутренний Service связан со всеми тремя backend pod. Каждый запрос через frontend обрабатывается одной из доступных реплик.

## Масштабирование backend

Deployment позволяет менять число реплик:

```cmd
kubectl scale deployment/backend --replicas=4
kubectl get pods -l app=backend
```

## Скриншоты 

### Состояние Kubernetes ресурсов
вывод `kubectl get deployments,pods,services`

![Deployment, pods и Services](screenshots/01-kubernetes-resources.png)

### Backend endpoints
вывод `kubectl get endpoints backend`

![Endpoints backend Service](screenshots/02-backend-endpoints.png)

### Ответ приложения через внешний frontend
вывод `minikube service frontend --url`

![URL туннеля Minikube](screenshots/03-frontend-response_1.png)
![Ответ backend, полученный через frontend](screenshots/03-frontend-response_2.png)

## Остановка и удаление ресурсов

Чтобы удалить приложения, выполните из корня репозитория:

```cmd
kubectl delete -f .\k8s\frontend-service.yaml
kubectl delete -f .\k8s\frontend-deployment.yaml
kubectl delete -f .\k8s\backend-service.yaml
kubectl delete -f .\k8s\backend-deployment.yaml
```

Чтобы остановить Minikube:

```cmd
minikube stop
```

Чтобы полностью удалить локальный кластер:

```cmd
minikube delete
```
