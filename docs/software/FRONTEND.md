# Frontend

## Citizen
`backend/templates/phone.html` and `backend/static/css/phone.css` implement the mobile portal. The citizen can submit SOS and use the local messaging/contact workflows supported by the backend. Location must remain user-initiated and must not become continuous tracking.

## Operator
`backend/templates/dashboard.html` and `backend/static/css/dashboard.css` implement incident monitoring, node registry, broadcast, activity and geographical visualization. Dashboard data is fetched from the backend; node coordinates are entered by the operator and must be real. Map tiles are requested from the local Pi endpoint only.

## Offline dependencies
Leaflet vendor files and raster MBTiles are deployment assets, not included. Missing assets must show a not-ready state.
