# herramientas

`fritz.py` arma diagramas de conexión en modo prototipo, con el aspecto de
Tinkercad. Usa los dibujos de protoboard de la biblioteca de Fritzing
(`/usr/share/fritzing/parts`, paquete `fritzing-parts`), dibuja aparte las
piezas que no están en la biblioteca (SEN0626, TP4056 con boost, LiPo) y
traza los cables de pin a pin. Inkscape saca el PNG.

Las piezas de Fritzing tienen licencia
[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/); los diagramas
que las usan quedan bajo la misma licencia.

Cada proyecto tiene su `diagrama.py` en `../N/`; ver `../1/diagrama.py`.
Unidad: 0.01 pulgadas (el paso de la protoboard es 10). Pines de la protoboard:
`"12A"`, rieles `W` (+) y `X` (−) abajo, `Z` (+) y `Y` (−) arriba.
