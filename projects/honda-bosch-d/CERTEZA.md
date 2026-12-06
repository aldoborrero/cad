# Certeza del diseño

**Tenemos certeza documental del pinout E003909 y del remapeo de conectores. No tenemos todavía una validación del harness en el coche.** No asigno un porcentaje: son comprobaciones diferentes.

| Parte | Qué está demostrado | Qué sigue pendiente |
|---|---|---|
| Pinout Honda 12P | E003909 coincide en los 8 pines usados, funciones y colores; Aldo confirma que extrajo los PDF de SIP seleccionando su VIN | Correspondencia con el conector físico |
| Orientación | Honda y JAE/comma tienen numeraciones coherentes para caras opuestas | Comprobar las marcas moldeadas en las piezas reales |
| PCB Bosch A | Mapeo completo idéntico entre `.sch` y `.brd` de comma | Revisión física de la placa donante y capacidad de las pistas reutilizadas |
| Cableado de la propuesta | Cada hilo llega al pin previsto del Molex18 o atraviesa directamente el calefactor | Fabricación, retención y medidas del conjunto real |
| Interceptación | La asignación propuesta coincide con CAN0/CAN2/CAN1 del port Bosch CAN-FD | Topología EU completa y origen de los comandos al EPS |
| Terminación | Se conocen las dos opciones y el funcionamiento de la caja v3 | Elegir 3–5 o 13–15 con medidas separadas de cámara y coche |
| Alimentación/calefactor | Funciones de los pines y rutas propuestas | Corriente, calibre, aislamiento, caída de tensión y protección |
| Software | Existe HONDA_CRV_6G con lateral y ACC stock | Firmware UDS, mensajes y funcionamiento del hardware EU |

El esquema es suficiente para **solicitar a comma la revisión y desarrollo del Harness D**. No está presentado como una especificación lista para producción o para activar control.

J1 es el Molex de 12 vías que se enchufa a la PCB Bosch A, J2 va a la cámara y J3 a la caja comma. El esquema dibuja cada conductor mediante cables continuos entre pines, sin etiquetas eléctricas. Los pines se ordenan para seguir el cableado; las vistas de cavidades separadas muestran su posición física. Los dos puentes figuran sin seleccionar. Las conexiones internas de la caja existente se explican, pero no forman parte del cable ni de su netlist.

El proyecto es editable en KiCad 10. Los archivos fuente, la lista de cables, la BOM de revisión y el borrador de issue en inglés se comparten desde el repositorio Git. Los PDF y PNG son exportaciones regenerables y quedan ignoradas por Git. No se incluyen documentos propietarios de Honda ni VIN; la issue no se publica automáticamente.
