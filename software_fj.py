import datetime
import traceback

# -------------------------------
# 1. Excepciones personalizadas
# -------------------------------
class FechaInvalidaError(Exception):
    pass

class ServicioNoDisponibleError(Exception):
    pass

class ClienteInvalidoError(Exception):
    pass

class ReservaInvalidaError(Exception):
    pass

# -------------------------------
# 2. Logger (archivo de logs)
# -------------------------------
class Logger:
    _instancia = None

    def __new__(cls):
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
            cls._instancia._inicializar()
        return cls._instancia

    def _inicializar(self):
        self.archivo = "eventos_y_errores.log"
        with open(self.archivo, "a", encoding="utf-8") as f:
            f.write(f"\n--- INICIO DE SESION {datetime.datetime.now()} ---\n")

    def registrar_evento(self, mensaje):
        with open(self.archivo, "a", encoding="utf-8") as f:
            f.write(f"[EVENTO] {datetime.datetime.now()}: {mensaje}\n")

    def registrar_error(self, mensaje, excepcion=None):
        with open(self.archivo, "a", encoding="utf-8") as f:
            f.write(f"[ERROR] {datetime.datetime.now()}: {mensaje}\n")
            if excepcion:
                f.write(f"       {type(excepcion).__name__}: {excepcion}\n")
                f.write(f"       {traceback.format_exc()}\n")

# -------------------------------
# 3. Clase abstracta Entidad
# -------------------------------
from abc import ABC, abstractmethod

class Entidad(ABC):
    @abstractmethod
    def validar(self):
        pass

# -------------------------------
# 4. Clase Cliente
# -------------------------------
class Cliente(Entidad):
    def __init__(self, id_cliente, nombre, email, telefono):
        self._id_cliente = id_cliente
        self._nombre = nombre
        self._email = email
        self._telefono = telefono
        self.validar()

    # Getters / Setters con encapsulación
    def get_id(self):
        return self._id_cliente

    def get_nombre(self):
        return self._nombre

    def set_nombre(self, nombre):
        if not nombre or len(nombre.strip()) < 3:
            raise ClienteInvalidoError("El nombre debe tener al menos 3 caracteres")
        self._nombre = nombre.strip()

    def get_email(self):
        return self._email

    def set_email(self, email):
        if "@" not in email or "." not in email:
            raise ClienteInvalidoError("Email inválido")
        self._email = email

    def validar(self):
        if not self._id_cliente or self._id_cliente <= 0:
            raise ClienteInvalidoError("ID de cliente inválido")
        self.set_nombre(self._nombre)
        self.set_email(self._email)
        if not self._telefono or len(self._telefono) < 7:
            raise ClienteInvalidoError("Teléfono inválido")

    def __repr__(self):
        return f"Cliente({self._id_cliente}, {self._nombre}, {self._email})"

# -------------------------------
# 5. Clase abstracta Servicio
# -------------------------------
class Servicio(Entidad, ABC):
    def __init__(self, id_servicio, nombre, precio_base):
        self._id = id_servicio
        self._nombre = nombre
        self._precio_base = precio_base
        self._disponible = True

    def esta_disponible(self):
        return self._disponible

    def set_disponible(self, estado):
        self._disponible = estado

    @abstractmethod
    def calcular_costo(self, duracion):
        pass

    @abstractmethod
    def describir(self):
        pass

    def validar(self):
        if self._id <= 0:
            raise ValueError("ID de servicio inválido")
        if self._precio_base < 0:
            raise ValueError("Precio base no puede ser negativo")

# Sobrecarga de calcular_costo (simulada con parámetros opcionales)
    def calcular_costo_con_impuestos(self, duracion, impuesto=0.19, descuento=0):
        costo_base = self.calcular_costo(duracion)
        total = costo_base * (1 + impuesto) - descuento
        return max(0, total)

# -------------------------------
# Servicios concretos
# -------------------------------
class ReservaSala(Servicio):
    def __init__(self, id_servicio, nombre, precio_base, capacidad):
        super().__init__(id_servicio, nombre, precio_base)
        self._capacidad = capacidad
        self.validar()

    def validar(self):
        super().validar()
        if self._capacidad <= 0:
            raise ValueError("Capacidad inválida")

    def calcular_costo(self, duracion):
        # duración en horas
        return self._precio_base * duracion

    def describir(self):
        return f"Sala '{self._nombre}', capacidad {self._capacidad}, precio/hora ${self._precio_base}"

class AlquilerEquipo(Servicio):
    def __init__(self, id_servicio, nombre, precio_base, tipo_equipo):
        super().__init__(id_servicio, nombre, precio_base)
        self._tipo_equipo = tipo_equipo
        self.validar()

    def validar(self):
        super().validar()
        if not self._tipo_equipo:
            raise ValueError("Tipo de equipo requerido")

    def calcular_costo(self, duracion):
        # duración en días
        return self._precio_base * duracion

    def describir(self):
        return f"Equipo '{self._nombre}', tipo {self._tipo_equipo}, precio/día ${self._precio_base}"

class AsesoriaEspecializada(Servicio):
    def __init__(self, id_servicio, nombre, precio_base, nivel_experto):
        super().__init__(id_servicio, nombre, precio_base)
        self._nivel_experto = nivel_experto  # junior, senior, master
        self.validar()

    def validar(self):
        super().validar()
        if self._nivel_experto not in ["junior", "senior", "master"]:
            raise ValueError("Nivel de experto inválido")

    def calcular_costo(self, duracion):
        # duración en horas
        factor = {"junior": 1, "senior": 1.5, "master": 2}
        return self._precio_base * duracion * factor[self._nivel_experto]

    def describir(self):
        return f"Asesoría '{self._nombre}', nivel {self._nivel_experto}, precio/hora base ${self._precio_base}"

# -------------------------------
# 6. Clase Reserva
# -------------------------------
class Reserva:
    def __init__(self, id_reserva, cliente, servicio, duracion, fecha_inicio):
        self._id = id_reserva
        self._cliente = cliente
        self._servicio = servicio
        self._duracion = duracion
        self._fecha_inicio = fecha_inicio
        self._estado = "PENDIENTE"
        self.validar()

    def validar(self):
        if not isinstance(self._cliente, Cliente):
            raise ReservaInvalidaError("Cliente no válido")
        if not isinstance(self._servicio, Servicio):
            raise ReservaInvalidaError("Servicio no válido")
        if self._duracion <= 0:
            raise ReservaInvalidaError("La duración debe ser positiva")
        if self._fecha_inicio < datetime.date.today():
            raise FechaInvalidaError("No se puede reservar en fecha pasada")
        if not self._servicio.esta_disponible():
            raise ServicioNoDisponibleError(f"Servicio {self._servicio.describir()} no disponible")

    def confirmar(self):
        if self._estado != "PENDIENTE":
            raise ReservaInvalidaError("Solo se puede confirmar una reserva PENDIENTE")
        self._estado = "CONFIRMADA"
        Logger().registrar_evento(f"Reserva {self._id} confirmada para {self._cliente.get_nombre()}")

    def cancelar(self):
        if self._estado == "CANCELADA":
            raise ReservaInvalidaError("Reserva ya cancelada")
        self._estado = "CANCELADA"
        Logger().registrar_evento(f"Reserva {self._id} cancelada")

    def procesar(self):
        if self._estado != "CONFIRMADA":
            raise ReservaInvalidaError("Solo se pueden procesar reservas confirmadas")
        costo = self._servicio.calcular_costo(self._duracion)
        self._estado = "PROCESADA"
        Logger().registrar_evento(f"Reserva {self._id} procesada, costo: ${costo:.2f}")
        return costo

    def __repr__(self):
        return f"Reserva {self._id}: {self._cliente.get_nombre()} - {self._servicio.describir()} - Estado: {self._estado}"

# -------------------------------
# 7. Sistema principal y simulación
# -------------------------------
class SistemaGestion:
    def __init__(self):
        self.logger = Logger()
        self.clientes = []
        self.servicios = []
        self.reservas = []

    def agregar_cliente(self, cliente):
        try:
            cliente.validar()
            self.clientes.append(cliente)
            self.logger.registrar_evento(f"Cliente agregado: {cliente}")
        except ClienteInvalidoError as e:
            self.logger.registrar_error("Error agregando cliente", e)

    def agregar_servicio(self, servicio):
        try:
            servicio.validar()
            self.servicios.append(servicio)
            self.logger.registrar_evento(f"Servicio agregado: {servicio.describir()}")
        except Exception as e:
            self.logger.registrar_error("Error agregando servicio", e)

    def crear_reserva(self, id_reserva, cliente_id, servicio_id, duracion, fecha_inicio):
        try:
            cliente = next((c for c in self.clientes if c.get_id() == cliente_id), None)
            if not cliente:
                raise ReservaInvalidaError(f"Cliente ID {cliente_id} no encontrado")

            servicio = next((s for s in self.servicios if s._id == servicio_id), None)
            if not servicio:
                raise ReservaInvalidaError(f"Servicio ID {servicio_id} no encontrado")

            reserva = Reserva(id_reserva, cliente, servicio, duracion, fecha_inicio)
            self.reservas.append(reserva)
            self.logger.registrar_evento(f"Reserva creada: {reserva}")
            return reserva
        except (ReservaInvalidaError, ServicioNoDisponibleError, FechaInvalidaError) as e:
            self.logger.registrar_error("Error creando reserva", e)
        except Exception as e:
            self.logger.registrar_error("Error inesperado creando reserva", e)
        return None

# Simulador de 10 operaciones
def simulacion():
    sistema = SistemaGestion()

    # Operaciones válidas e inválidas
    print("=== SIMULACIÓN DE OPERACIONES ===")

    # 1. Cliente válido
    try:
        c1 = Cliente(1, "Ana López", "ana@mail.com", "1234567")
        sistema.agregar_cliente(c1)
    except Exception as e:
        print(f"Fallo: {e}")

    # 2. Cliente inválido (email mal)
    try:
        c2 = Cliente(2, "Juan", "juanmail", "5551234")
        sistema.agregar_cliente(c2)
    except Exception as e:
        print(f"Error controlado: {e}")

    # 3. Cliente inválido (nombre muy corto)
    try:
        c3 = Cliente(3, "A", "a@b.com", "1111111")
        sistema.agregar_cliente(c3)
    except Exception as e:
        print(f"Error controlado: {e}")

    # 4. Servicio válido (sala)
    s1 = ReservaSala(101, "Sala Innovación", 50, 10)
    sistema.agregar_servicio(s1)

    # 5. Servicio inválido (capacidad negativa)
    try:
        s2 = ReservaSala(102, "Sala Error", 40, -5)
        sistema.agregar_servicio(s2)
    except Exception as e:
        print(f"Error controlado: {e}")

    # 6. Servicio válido (equipo)
    s3 = AlquilerEquipo(201, "Laptop Gamer", 30, "computadora")
    sistema.agregar_servicio(s3)

    # 7. Servicio válido (asesoría)
    s4 = AsesoriaEspecializada(301, "Python Avanzado", 100, "senior")
    sistema.agregar_servicio(s4)

    # 8. Reserva válida
    fecha_ok = datetime.date.today() + datetime.timedelta(days=2)
    reserva1 = sistema.crear_reserva(1001, 1, 101, 3, fecha_ok)
    if reserva1:
        reserva1.confirmar()
        costo = reserva1.procesar()
        print(f"Reserva procesada, costo final (con impuestos 19%): {s1.calcular_costo_con_impuestos(3, 0.19, 0):.2f}")

    # 9. Reserva inválida (fecha pasada)
    fecha_pasada = datetime.date.today() - datetime.timedelta(days=1)
    sistema.crear_reserva(1002, 1, 101, 2, fecha_pasada)

    # 10. Reserva con servicio no disponible (deshabilitamos servicio)
    s1.set_disponible(False)
    sistema.crear_reserva(1003, 1, 101, 1, fecha_ok)

    # 11. Reserva con cliente inexistente
    sistema.crear_reserva(1004, 999, 201, 5, fecha_ok)

    print("\n=== REVISAR LOG EN 'eventos_y_errores.log' ===")

if __name__ == "__main__":
    simulacion()