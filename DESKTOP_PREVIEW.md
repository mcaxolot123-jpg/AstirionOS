# AstirionOS Desktop Preview 0.2

Primera base del escritorio personalizado de AstirionOS sobre Arch Linux y ArchISO.

## Componentes

- Wayfire: compositor Wayland, animaciones y desenfoque de ventanas.
- Waybar: barra de tareas y estado del sistema.
- Wofi: lanzador de aplicaciones.
- SwayNC: centro de notificaciones, historial y modo No molestar.
- Foot: terminal.
- Thunar: explorador de archivos.
- Centro de Control GTK4 propio: apariencia, pantalla, dispositivos, red, rendimiento, notificaciones y mantenimiento.

## Identidad visual

Superficies de carbón oscuro translúcido, acentos rojos discretos y plata mate. Se evita el acabado cromado o los reflejos metálicos fuertes. El desenfoque lo compone Wayfire; la transparencia se define en Waybar, Mako y el Centro de Control.

## Alcance de esta vista previa

El perfil de escritorio se prepara inicialmente para x86_64. La cuenta `astirion` y el acceso automático se limitan a la sesión LIVE de prueba. No se debe reutilizar la regla temporal de sudo sin contraseña en una instalación permanente.

SERAPHIM aparece como módulo futuro: no hay un agente de IA conectado en esta versión. El historial persistente de notificaciones, un instalador gráfico propio y el gestor de aplicaciones también quedan pendientes.

## Compilación

Desde un host Arch Linux actualizado, instala `archiso` y ejecuta `./build-iso.sh`. El script eleva permisos con sudo, prepara las carpetas de trabajo y deja la ISO en `out/`. La primera ISO debe probarse en QEMU antes de instalarse en hardware real.

Esta rama es una base de desarrollo. La ISO aún debe compilarse y probarse; la comprobación de sintaxis del script Python no sustituye una prueba de sesión gráfica completa.
