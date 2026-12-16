# ms-chao

Microservicio HTTP mínimo escrito en Python 3.12 (solo librería estándar) que forma parte del proyecto final del curso. Es consumido internamente por el servicio hermano **ms-hola**.

## Qué hace

Expone un servidor HTTP (`ThreadingHTTPServer`) en `0.0.0.0:PORT` (variable de entorno `PORT`, por defecto `8000`). Los logs se escriben solo en stdout y el proceso se cierra ordenadamente al recibir `SIGTERM`.

## Endpoints

| Método | Ruta    | Respuesta                        |
|--------|---------|----------------------------------|
| GET    | `/chao` | `200` `text/plain` con `chao`    |
| GET    | `/live` | `200` `text/plain` con `ok`      |
| *      | otra    | `404`                            |

## Ejecución local

Con Python:

```bash
PORT=8001 python main.py
curl http://localhost:8001/chao   # chao
curl http://localhost:8001/live   # ok
```

Con Docker:

```bash
docker build -t ms-chao:local .
docker run --rm -p 8001:8000 ms-chao:local
curl http://localhost:8001/chao
```

La imagen corre como usuario no root (`USER 1001`) y funciona con cualquier UID arbitrario, como exige OpenShift.

## Manifiestos (`k8s/`)

- `configmap.yaml`: ConfigMap `ms-chao-config` con `PORT`, inyectado vía `envFrom`.
- `deployment.yaml`: Deployment `ms-chao` con recursos (requests 50m/64Mi, limits 200m/128Mi), probes de liveness y readiness en `/live`. No define `replicas` porque las gestiona el HPA.
- `service.yaml`: Service `ms-chao` tipo `ClusterIP` en el puerto 8000. No hay Route: el servicio es solo interno (lo consume `ms-hola` en `http://ms-chao:8000/chao`).
- `hpa.yaml`: HorizontalPodAutoscaler (autoscaling/v2) de 1 a 3 réplicas al 80% de CPU.

Los manifiestos no fijan namespace; se aplican en el proyecto seleccionado con `oc project`.

## Pipeline CI/CD

Archivo `.github/workflows/ci-cd.yml`, se ejecuta en cada push a `main` (y manualmente con `workflow_dispatch`):

1. **build**: construye la imagen y la publica en Docker Hub como `docker.io/edisonpaul4/ms-chao:<sha>` y `:latest`.
2. **deploy**: instala `oc`, inicia sesión en OpenShift, aplica `k8s/`, actualiza la imagen del Deployment al tag `<sha>` con `oc set image` y espera el rollout.

## Secrets requeridos en GitHub

| Secret                | Descripción                                   |
|-----------------------|-----------------------------------------------|
| `DOCKERHUB_PAT`       | Personal Access Token de Docker Hub           |
| `OPENSHIFT_SERVER`    | URL del API server de OpenShift               |
| `OPENSHIFT_TOKEN`     | Token de acceso a OpenShift                   |
| `OPENSHIFT_NAMESPACE` | Proyecto/namespace donde se despliega         |
