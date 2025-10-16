from __future__ import annotations
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Dict, List, Tuple, Optional
import uuid

# ==========================
#  MODELO DE MENSAJERÍA
# ==========================

class Mensaje:
    """
    Representa un mensaje de correo.
    """
    def __init__(self, remitente: str, destinatario: str, asunto: str, cuerpo: str):
        if not destinatario:
            raise ValueError("El mensaje debe tener destinatario.")
        self.__id = str(uuid.uuid4())
        self.__remitente = remitente
        self.__destinatario = destinatario
        self.__asunto = asunto
        self.__cuerpo = cuerpo
        self.__fecha = datetime.now()
        self.__leido = False

    @property
    def id(self) -> str:
        return self.__id

    @property
    def remitente(self) -> str:
        return self.__remitente

    @property
    def destinatario(self) -> str:
        return self.__destinatario

    @property
    def asunto(self) -> str:
        return self.__asunto

    @property
    def cuerpo(self) -> str:
        return self.__cuerpo

    @property
    def fecha(self) -> datetime:
        return self.__fecha

    @property
    def leido(self) -> bool:
        return self.__leido

    def marcar_leido(self) -> None:
        self.__leido = True

    def marcar_no_leido(self) -> None:
        self.__leido = False

    def __repr__(self) -> str:
        estado = "✓" if self.__leido else "•"
        return f"<Mensaje {estado} {self.__id[:8]} '{self.__asunto}'>"


class Carpeta:
    """
    Nodo del árbol de carpetas (estructura recursiva).
    Contiene mensajes y subcarpetas.
    """
    def __init__(self, nombre: str, padre: Optional["Carpeta"] = None):
        self.__nombre = nombre
        self.__mensajes: List[Mensaje] = []
        self.__subcarpetas: Dict[str, Carpeta] = {}
        self.__padre = padre  # permite navegar hacia arriba

    # ------- Propiedades -------
    @property
    def nombre(self) -> str:
        return self.__nombre

    @property
    def subcarpetas(self) -> Dict[str, "Carpeta"]:
        return self.__subcarpetas

    @property
    def padre(self) -> Optional["Carpeta"]:
        return self.__padre

    # ------- Gestión de mensajes -------
    def agregar_mensaje(self, mensaje: Mensaje) -> None:
        """Agrega un mensaje a la carpeta. O(1)."""
        self.__mensajes.append(mensaje)

    def quitar_mensaje(self, mensaje: Mensaje) -> None:
        """
        Quita un mensaje de la carpeta. O(m), donde m = len(mensajes de esta carpeta).
        Lanza ValueError si no está.
        """
        self.__mensajes.remove(mensaje)

    def mensajes(self) -> List[Mensaje]:
        """Devuelve una copia de la lista de mensajes."""
        return list(self.__mensajes)

    def obtener_por_indice(self, idx: int) -> Optional[Mensaje]:
        if 0 <= idx < len(self.__mensajes):
            return self.__mensajes[idx]
        return None

    # ------- Gestión de subcarpetas -------
    def agregar_subcarpeta(self, carpeta: "Carpeta") -> None:
        """
        Agrega una subcarpeta existente como hija (ajustada al nombre pedido por la consigna).
        """
        if carpeta.nombre in self.__subcarpetas:
            raise ValueError(f"La subcarpeta '{carpeta.nombre}' ya existe.")
        carpeta._Carpeta__padre = self
        self.__subcarpetas[carpeta.nombre] = carpeta

    def crear_subcarpeta(self, nombre: str) -> "Carpeta":
        """
        Helper para crear + agregar una subcarpeta nueva.
        """
        if nombre in self.__subcarpetas:
            raise ValueError(f"La subcarpeta '{nombre}' ya existe.")
        nueva = Carpeta(nombre, padre=self)
        self.__subcarpetas[nombre] = nueva
        return nueva

    def obtener_subcarpeta(self, nombre: str) -> Optional["Carpeta"]:
        return self.__subcarpetas.get(nombre)

    # ------- Listados / utilitarios -------
    def listar_mensajes(self, con_indices: bool = False) -> None:
        if not self.__mensajes:
            print("No hay mensajes.")
            return
        for i, m in enumerate(self.__mensajes, start=1):
            marca = "✓" if m.leido else "•"
            pref = f"{i}. " if con_indices else ""
            print(f"{pref}✉️ {marca} {m.fecha:%Y-%m-%d %H:%M} | De: {m.remitente} | Asunto: {m.asunto} |  Mensaje: {m.cuerpo}")

    def listar_contenido(self, nivel: int = 0) -> None:
        indent = "  " * nivel
        print(f"{indent}📁 {self.__nombre}")
        for m in self.__mensajes:
            marca = "✓" if m.leido else "•"
            print(f"{indent}   {marca} {m.asunto}")
        for sub in self.__subcarpetas.values():
            sub.listar_contenido(nivel + 1)

    # Movimiento por índice (conservado por compatibilidad de UI)
    def mover_mensaje_a(self, indice: int, carpeta_destino: "Carpeta") -> None:
        if 0 <= indice < len(self.__mensajes):
            mensaje = self.__mensajes.pop(indice)
            carpeta_destino.agregar_mensaje(mensaje)
        else:
            raise IndexError("Índice de mensaje fuera de rango")

    # Búsqueda simple (texto en asunto/remitente) – usada por UI
    def buscar_mensajes(self, texto: str) -> List[Tuple["Carpeta", Mensaje]]:
        texto = texto.lower()
        encontrados = [
            (self, m) for m in self.__mensajes
            if texto in m.asunto.lower() or texto in m.remitente.lower()
        ]
        for sub in self.__subcarpetas.values():
            encontrados.extend(sub.buscar_mensajes(texto))
        return encontrados


class Usuario:
    """
    Representa a un usuario con un árbol de carpetas bajo una raíz.
    (Se mantiene este diseño y se añade SistemaCorreo como controlador externo)
    """
    def __init__(self, nombre: str, email: str):
        self.__nombre = nombre
        self.__email = email
        self.__raiz = Carpeta("Root")
        self.__raiz.crear_subcarpeta("Entrada")
        self.__raiz.crear_subcarpeta("Enviados")

    @property
    def nombre(self) -> str:
        return self.__nombre

    @nombre.setter
    def nombre(self, nuevo_nombre: str) -> None:
        if not nuevo_nombre:
            raise ValueError("El nombre no puede ser vacío.")
        self.__nombre = nuevo_nombre

    @property
    def email(self) -> str:
        return self.__email

    def raiz(self) -> Carpeta:
        return self.__raiz

    # --- Helpers sobre carpetas comunes ---
    def bandeja_entrada(self) -> Carpeta:
        return self.__raiz.obtener_subcarpeta("Entrada")

    def carpeta_enviados(self) -> Carpeta:
        return self.__raiz.obtener_subcarpeta("Enviados")

    # --- Navegación por ruta ---
    def obtener_carpeta_por_ruta(self, ruta: str) -> Carpeta:
        partes = ruta.strip("/").split("/")
        actual = self.__raiz
        for p in partes:
            sub = actual.obtener_subcarpeta(p)
            if not sub:
                raise ValueError(f"No existe la carpeta '{p}' en la ruta '{ruta}'")
            actual = sub
        return actual

    # --- Mensajería básica ---
    def redactar(self, destinatario: str, asunto: str, cuerpo: str) -> Mensaje:
        return Mensaje(self.email, destinatario, asunto, cuerpo)

    def enviar_mensaje(self, servidor: "IMensajeria", destinatario: str, asunto: str, cuerpo: str) -> None:
        msg = self.redactar(destinatario, asunto, cuerpo)
        servidor.enviar(msg)

    def listar_mensajes(self) -> None:
        print(f"\nMensajes de {self.__nombre} (Entrada):")
        self.bandeja_entrada().listar_mensajes()

    def listar_enviados(self) -> None:
        print(f"\nMensajes de {self.__nombre} (Enviados):")
        self.carpeta_enviados().listar_mensajes()


# ==========================
#  CONTROLADOR DEL ÁRBOL
# ==========================

class SistemaCorreo:
    """
    Controla operaciones sobre el árbol de carpetas:
    - mover_mensaje(mensaje, carpeta_destino)
    - buscar_mensajes_recursivo(criterio, valor, carpeta_actual)

    Complejidades pedidas (consigna):
    - mover_mensaje:
        Temporal: O(N + C + m)   | Espacial: O(D)
        (N=mensajes totales, C=carpetas, D=profundidad, m=mensajes de carpeta origen)
    - buscar_mensajes_recursivo:
        Temporal: O(N + C)       | Espacial: O(N + D)
    """
    def __init__(self, carpeta_raiz: Carpeta):
        self.carpeta_raiz = carpeta_raiz

    def _find_message_in_tree(self, carpeta: Carpeta, mensaje: Mensaje) -> Optional[Carpeta]:
        """
        Busca recursivamente la carpeta que contiene 'mensaje'.
        - Temporal: visita cada carpeta y compara mensajes => O(N + C)
        - Espacial: profundidad de la recursión => O(D)
        """
        for m in carpeta.mensajes():
            if m.id == mensaje.id:
                return carpeta
        for sub in carpeta.subcarpetas.values():
            hallada = self._find_message_in_tree(sub, mensaje)
            if hallada:
                return hallada
        return None

    def mover_mensaje(self, mensaje: Mensaje, carpeta_destino: Carpeta) -> None:
        """
        Mueve un mensaje encontrado en el árbol hacia 'carpeta_destino'.
        """
        origen = self._find_message_in_tree(self.carpeta_raiz, mensaje)
        if not origen:
            raise ValueError("Mensaje no encontrado en el árbol.")
        origen.quitar_mensaje(mensaje)
        carpeta_destino.agregar_mensaje(mensaje)

    def buscar_mensajes_recursivo(
        self,
        criterio: str,
        valor: str,
        carpeta_actual: Optional[Carpeta] = None
    ) -> List[Mensaje]:
        """
        Busca recursivamente por 'criterio' en todo el árbol.
        Criterios soportados: 'asunto', 'remitente' (extensible).
        """
        if carpeta_actual is None:
            carpeta_actual = self.carpeta_raiz

        valor_l = valor.lower()
        resultados: List[Mensaje] = []

        for m in carpeta_actual.mensajes():
            if criterio == "asunto" and valor_l in m.asunto.lower():
                resultados.append(m)
            elif criterio == "remitente" and valor_l in m.remitente.lower():
                resultados.append(m)

        for sub in carpeta_actual.subcarpetas.values():
            resultados.extend(self.buscar_mensajes_recursivo(criterio, valor, sub))

        return resultados


# ==========================
#  INTERFAZ / SERVIDOR
# ==========================

class IMensajeria(ABC):
    @abstractmethod
    def enviar(self, m: Mensaje) -> None:
        raise NotImplementedError

    @abstractmethod
    def recibir(self, email: str) -> List[Mensaje]:
        raise NotImplementedError

    @abstractmethod
    def listar(self, email: str, carpeta: str) -> List[Mensaje]:
        raise NotImplementedError


class ServidorCorreo(IMensajeria):
    """
    Servidor simple que entrega mensajes si el remitente/destinatario están registrados.
    """
    def __init__(self):
        self.__usuarios: Dict[str, Usuario] = {}

    def registrar_usuario(self, usuario: Usuario) -> None:
        if usuario.email in self.__usuarios:
            raise ValueError(f"Ya existe un usuario con email {usuario.email}")
        self.__usuarios[usuario.email] = usuario

    def _require_user(self, email: str) -> Usuario:
        u = self.__usuarios.get(email)
        if not u:
            raise ValueError(f"Usuario no registrado: {email}")
        return u

    def enviar(self, m: Mensaje) -> None:
        # Guarda en 'Enviados' del remitente si está registrado
        try:
            remitente = self._require_user(m.remitente)
            remitente.carpeta_enviados().agregar_mensaje(m)
        except ValueError:
            pass

        # Entrega en 'Entrada' del destinatario si está registrado
        try:
            destinatario = self._require_user(m.destinatario)
            destinatario.bandeja_entrada().agregar_mensaje(m)
            print(f"Mensaje entregado a {destinatario.nombre}")
        except ValueError:
            print("Destinatario no encontrado en el servidor.")

    def recibir(self, email: str) -> List[Mensaje]:
        u = self._require_user(email)
        return u.bandeja_entrada().mensajes()

    def listar(self, email: str, carpeta: str) -> List[Mensaje]:
        u = self._require_user(email)
        return u.obtener_carpeta_por_ruta(carpeta).mensajes()


# ==========================
#  UI / MENÚS
# ==========================

def seleccionar_carpeta(usuario: Usuario) -> Optional[Carpeta]:
    print("\nSeleccionar carpeta:")
    print("1. Entrada")
    print("2. Enviados")
    elec = input("Opción: ").strip()
    if elec == "1":
        return usuario.bandeja_entrada()
    if elec == "2":
        return usuario.carpeta_enviados()
    print("Opción inválida.")
    return None


def crear_subcarpeta_menu(usuario: Usuario) -> None:
    print("\n-- Crear subcarpeta --")
    ruta = input("Ruta base (ej: 'Entrada' o 'Enviados/Proyectos'): ").strip()
    try:
        base = usuario.obtener_carpeta_por_ruta(ruta)
    except ValueError as e:
        print(e)
        return
    nombre = input("Nombre de la nueva subcarpeta: ").strip()
    try:
        base.crear_subcarpeta(nombre)
        print(f"Subcarpeta '{nombre}' creada en '{ruta}'.")
    except ValueError as e:
        print(e)


def mover_mensaje_menu(usuario: Usuario, sistema: SistemaCorreo) -> None:
    print("\n-- Mover Mensaje --")
    origen = input("Ruta de la carpeta de origen: ").strip()
    try:
        carpeta_origen = usuario.obtener_carpeta_por_ruta(origen)
    except ValueError as e:
        print(e)
        return

    carpeta_origen.listar_mensajes(con_indices=True)
    idx = input("Número del mensaje a mover: ").strip()
    if not idx.isdigit():
        print("Debe ingresar un número válido.")
        return
    idx = int(idx) - 1
    mensaje = carpeta_origen.obtener_por_indice(idx)
    if not mensaje:
        print("Mensaje no encontrado en esa posición.")
        return

    destino = input("Ruta de la carpeta de destino: ").strip()
    try:
        carpeta_destino = usuario.obtener_carpeta_por_ruta(destino)
    except ValueError as e:
        print(e)
        return

    try:
        # Usa la firma pedida por la consigna (mover por Mensaje, no por índice)
        sistema.mover_mensaje(mensaje, carpeta_destino)
        print("Mensaje movido correctamente.")
    except Exception as e:
        print(f"Error: {e}")


def buscar_mensajes_menu(usuario: Usuario, sistema: SistemaCorreo) -> None:
    print("\n-- Buscar mensajes (recursivo) --")
    print("Criterios disponibles: asunto | remitente")
    criterio = input("Criterio: ").strip().lower()
    if criterio not in {"asunto", "remitente"}:
        print("Criterio inválido.")
        return
    valor = input("Valor a buscar: ").strip()

    resultados = sistema.buscar_mensajes_recursivo(criterio, valor)
    if not resultados:
        print("No se encontraron mensajes.")
        return

    print(f"Se encontraron {len(resultados)} mensajes:")
    for m in resultados:
        print(f"  ✉️ De: {m.remitente} | Asunto: {m.asunto} | Fecha: {m.fecha:%Y-%m-%d %H:%M}")


def explorar_carpeta(carpeta: Carpeta) -> None:
    while True:
        print(f"\n📁 Carpeta actual: {carpeta.nombre}")

        if carpeta.subcarpetas:
            print("Subcarpetas:")
            for i, sub in enumerate(carpeta.subcarpetas.values(), start=1):
                print(f"{i}. {sub.nombre}")
        else:
            print("No hay subcarpetas.")

        if carpeta.mensajes():
            print("\nMensajes:")
            for i, m in enumerate(carpeta.mensajes(), start=1):
                estado = "✓" if m.leido else "•"
                print(f" {i}. ✉️ {estado} de {m.remitente} | Asunto: {m.asunto} | Mensaje: {m.cuerpo}")
        else:
            print("No hay mensajes en esta carpeta.")

        print("\nOpciones")
        print(" 1 - Entrar en subcarpeta")
        print(" 2 - Volver a la carpeta anterior")
        print(" 3 - Salir del explorador")
        opcion = input("Elegí una opción: ").strip().lower()

        if opcion == "1":
            if not carpeta.subcarpetas:
                print("No hay subcarpetas.")
                continue
            num = input("Número de la subcarpeta: ").strip()
            if not num.isdigit() or int(num) < 1 or int(num) > len(carpeta.subcarpetas):
                print("Número inválido.")
                continue
            sub = list(carpeta.subcarpetas.values())[int(num) - 1]
            explorar_carpeta(sub)
        elif opcion == "2":
            if carpeta.padre:
                return
            else:
                print("Ya estás en la carpeta principal.")
        elif opcion == "3":
            break
        else:
            print("Opción inválida.")


def menu(usuario: Usuario, servidor: ServidorCorreo, sistema: SistemaCorreo) -> None:
    while True:
        print("\n--- MENÚ ---")
        print("1. Enviar mensaje")
        print("2. Ver bandeja de entrada")
        print("3. Ver enviados")
        print("4. Marcar como leído")
        print("5. Marcar como no leído")
        print("6. Cambiar nombre de usuario")
        print("7. Salir")
        print("8. Crear subcarpeta")
        print("9. Ver estructura de carpetas")
        print("10. Mover mensaje entre carpetas")
        print("11. Buscar mensajes (recursivo por criterio)")

        opcion = input("Elegí una opción: ").strip()

        if opcion == "1":
            destinatario = input("Email del destinatario: ").strip()
            asunto = input("Asunto: ").strip()
            cuerpo = input("Mensaje: ").strip()
            usuario.enviar_mensaje(servidor, destinatario, asunto, cuerpo)

        elif opcion == "2":
            print()
            usuario.bandeja_entrada().listar_mensajes(con_indices=True)

        elif opcion == "3":
            print()
            usuario.carpeta_enviados().listar_mensajes(con_indices=True)

        elif opcion in {"4", "5"}:
            carpeta = seleccionar_carpeta(usuario)
            if carpeta is None:
                continue
            print()
            carpeta.listar_mensajes(con_indices=True)
            idx_txt = input("Número de mensaje: ").strip()
            if not idx_txt.isdigit():
                print("Índice inválido.")
                continue
            idx = int(idx_txt) - 1
            msg = carpeta.obtener_por_indice(idx)
            if not msg:
                print("Mensaje no encontrado.")
                continue
            if opcion == "4":
                msg.marcar_leido()
                print("Mensaje marcado como leído.")
            else:
                msg.marcar_no_leido()
                print("Mensaje marcado como no leído.")

        elif opcion == "6":
            nuevo_nombre = input("Nuevo nombre: ").strip()
            try:
                usuario.nombre = nuevo_nombre
                print("Nombre actualizado.")
            except ValueError as e:
                print(f"Error: {e}")

        elif opcion == "7":
            print("¡Hasta luego!")
            break

        elif opcion == "8":
            crear_subcarpeta_menu(usuario)

        elif opcion == "9":
            usuario.raiz().listar_contenido()

        elif opcion == "10":
            mover_mensaje_menu(usuario, sistema)

        elif opcion == "11":
            buscar_mensajes_menu(usuario, sistema)

        else:
            print("Opción inválida.")


# ==========================
#  MAIN (DEMO)
# ==========================

if __name__ == "__main__":
    servidor = ServidorCorreo()
    usuario1 = Usuario("Luis", "luis@mail.com")
    usuario2 = Usuario("Ana", "ana@mail.com")
    servidor.registrar_usuario(usuario1)
    servidor.registrar_usuario(usuario2)

    # SistemaCorreo controla el árbol de 'usuario1'
    sistema = SistemaCorreo(usuario1.raiz())

    # Demo simple: enviar un mensaje para tener algo que mover/buscar
    usuario1.enviar_mensaje(servidor, "ana@mail.com", "Reunión", "Nos vemos mañana a las 10.")
    usuario2.enviar_mensaje(servidor, "luis@mail.com", "Respuesta", "Confirmado, gracias.")

    # Menú de usuario1
    menu(usuario1, servidor, sistema)
