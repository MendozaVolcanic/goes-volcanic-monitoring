# S33b: 31 horas de Nevados de Chillán para revisar con las cámaras del OVDAS

**Para qué.** Para saber si nuestro detector GOES-19 ve pluma que VOLCAT no dibuja, hace falta una verdad que no sea
ninguno de los dos. Las cámaras del OVDAS lo son. Esta carpeta trae una planilla con 31 horas de día, entre el 24-10 y
el 22-11-2026, para que alguien del OVDAS mire la cámara a esa hora y anote qué se ve.

**Qué hay que hacer (Nicolás).**
1. Entregar `C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\.claude\worktrees\s33-auditoria-1d44bf\docs\own_volcat\s33b_lista_ovdas\PLANILLA_OVDAS.csv`
   (separada por punto y coma; abre en Excel) a quien revise las cámaras. La sesión no envía nada.
2. Pedir que no se le diga a quien revise de dónde sale cada hora: la planilla no lo dice, a propósito. Si sabe cuáles
   son "las de VOLCAT", tiende a ver lo que espera.
3. Por cada hora: visibilidad del cráter, si se ve pluma, si tiene ceniza (gris o café) o es blanca, hacia dónde va,
   altura aproximada, qué cámara. Si la cámara no tiene imagen o el cráter está cubierto, anotarlo así: esa hora no
   cuenta como "no hay pluma".
4. Devolver la planilla llena. Se lee con la regla escrita antes del sorteo (`criterio_2026-12-01.md`, §4).

**De dónde salen las horas** (no se le dice a quien revisa): 10 horas en que nuestro detector (unión S26a, medido
contra oct-nov 2025) dispara y VOLCAT no dibuja; 9 en que VOLCAT dibuja (control: ahí la cámara debería ver pluma); 12
en que ninguno de los dos marca nada (control del otro lado). Una hora por día y estrato, sorteo con semilla fija. La
clave está en `D:\goes_notas\s33\s33b\clave_estratos.csv`; su SHA-256 está en `resultados/sorteo.json`, así que no se
puede cambiar después sin que se note.

**Qué puede salir.** Con 10 horas en el estrato que importa sólo un efecto grande se ve (por ejemplo, 6 de 10 con
ceniza contra 2 de 12 en el control). Si las cámaras ven pluma igual a toda hora, que es lo que describe la observación del
OVDAS para 2026, la planilla no puede separar y el resultado es descriptivo: igual sirve como la primera verdad de terreno
fechada contra la que se puede medir cualquier detector, también VOLCAT.

**Reproducir el sorteo.** `python -I -B C:\Users\nmend\OneDrive\Escritorio\claude\Volcanologia\Goes\.claude\worktrees\s33-auditoria-1d44bf\docs\own_volcat\s33b_lista_ovdas\scripts\s33b_sortear.py`
(lee `D:\goes_notas\s26\s26a\tabla_2026.csv`, SHA-256 en `sorteo.json`).
