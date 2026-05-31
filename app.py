
import csv
import os


#  CLASE: Cliente
class Cliente:
    def __init__(self, id: int, nombre: str, email: str, ciudad: str, edad: int):
        self._id     = id
        self._nombre = nombre
        self._email  = email
        self._ciudad = ciudad
        self._edad   = edad

    # Getters
    def getId(self)     -> int:   return self._id
    def getNombre(self) -> str:   return self._nombre
    def getEmail(self)  -> str:   return self._email
    def getCiudad(self) -> str:   return self._ciudad
    def getEdad(self)   -> int:   return self._edad

    # Setters
    def setNombre(self, v: str): self._nombre = v
    def setEmail(self,  v: str): self._email  = v
    def setCiudad(self, v: str): self._ciudad = v
    def setEdad(self,   v: int): self._edad   = v

    def __str__(self):
        return (
            f"  ID      : {self._id}\n"
            f"  Nombre  : {self._nombre}\n"
            f"  Email   : {self._email}\n"
            f"  Ciudad  : {self._ciudad}\n"
            f"  Edad    : {self._edad} años"
        )


#  CLASE: ValidadorRegistro
class ValidadorRegistro:
    def __init__(self):
        self.camposRequeridos = 5  

    def esValido(self, fila: dict) -> bool:
        """Devuelve True si la fila tiene todos los campos requeridos y correctos."""
        try:
            if len(fila) < self.camposRequeridos:
                return False

            id_v   = int(str(fila.get("id",     "")).strip())
            nombre = str(fila.get("nombre",  "")).strip()
            email  = str(fila.get("email",   "")).strip()
            ciudad = str(fila.get("ciudad",  "")).strip()
            edad_v = int(str(fila.get("edad",    "")).strip())

            if not nombre or not ciudad:
                return False
            if "@" not in email or "." not in email:
                return False
            if edad_v < 0 or edad_v > 130:
                return False

            return True

        except (ValueError, TypeError):
            return False

    def reportarError(self, fila: dict, num_linea: int) -> str:
        """Genera un mensaje descriptivo del error en la fila."""
        try:
            int(str(fila.get("id", "")).strip())
        except (ValueError, TypeError):
            return f"  Línea {num_linea}: ID inválido → {dict(fila)}"

        try:
            edad_v = int(str(fila.get("edad", "")).strip())
            if edad_v < 0 or edad_v > 130:
                return f"  Línea {num_linea}: edad fuera de rango ({edad_v})"
        except (ValueError, TypeError):
            return f"  Línea {num_linea}: edad no es número → {dict(fila)}"

        email = str(fila.get("email", "")).strip()
        if "@" not in email:
            return f"  Línea {num_linea}: email inválido → '{email}'"

        return f"  Línea {num_linea}: campo vacío o faltante → {dict(fila)}"


#  CLASE: CargadorCSV
class CargadorCSV:
    def __init__(self, rutaArchivo: str):
        self.rutaArchivo = rutaArchivo
        self._errores: list[str] = []

    def leerLineas(self) -> list[dict]:
        """Lee todas las filas del CSV como lista de diccionarios."""
        if not os.path.exists(self.rutaArchivo):
            print(f"[ERROR] Archivo no encontrado: {self.rutaArchivo}")
            return []

        with open(self.rutaArchivo, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            return list(reader), reader

    def cargar(self) -> list[Cliente]:
        """RF1: Carga registros válidos e ignora los inválidos. Retorna List<Cliente>."""
        self._errores = []
        clientes: list[Cliente] = []

        if not os.path.exists(self.rutaArchivo):
            print(f"[ERROR] Archivo no encontrado: {self.rutaArchivo}")
            return clientes

        validador = ValidadorRegistro()

        with open(self.rutaArchivo, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)

            for num_linea, fila in enumerate(reader, start=2):
                fila = {k.strip().lower(): v for k, v in fila.items()}

                if validador.esValido(fila):
                    cliente = Cliente(
                        id     = int(str(fila["id"]).strip()),
                        nombre = str(fila["nombre"]).strip(),
                        email  = str(fila["email"]).strip(),
                        ciudad = str(fila["ciudad"]).strip(),
                        edad   = int(str(fila["edad"]).strip()),
                    )
                    clientes.append(cliente)
                else:
                    self._errores.append(
                        validador.reportarError(fila, num_linea)
                    )

        return clientes

    def mostrarErrores(self):
        if not self._errores:
            print("Sin registros inválidos.")
        else:
            print(f"  Se omitieron {len(self._errores)} registro(s) inválido(s):")
            for err in self._errores[:10]:
                print(err)
            if len(self._errores) > 10:
                print(f"  ... y {len(self._errores) - 10} más.")


#  CLASE: RepositorioClientes
class RepositorioClientes:
    def __init__(self):
        self._clientes: list[Cliente] = []

    def agregar(self, c: Cliente) -> None:
        self._clientes.append(c)

    def obtenerTodos(self) -> list[Cliente]:
        return list(self._clientes)

    def cantidadRegistros(self) -> int:
        return len(self._clientes)


#  CLASE: ServicioBusqueda
class ServicioBusqueda:
    def __init__(self, repo: RepositorioClientes):
        self.repo = repo
        self._indice: dict[int, Cliente] = {
            c.getId(): c for c in repo.obtenerTodos()
        }

    def buscarPorId(self, id: int) -> Cliente | None:
        """RF2: Busca un cliente por ID."""
        return self._indice.get(id)

    def listarPorCiudad(self, ciudad: str) -> list[Cliente]:
        """RF3: Lista todos los clientes de una ciudad."""
        ciudad_lower = ciudad.strip().lower()
        return [
            c for c in self.repo.obtenerTodos()
            if c.getCiudad().lower() == ciudad_lower
        ]

    def ordenarPorEdad(self) -> list[Cliente]:
        """RF4: Lista todos los clientes ordenados de menor a mayor edad."""
        return sorted(self.repo.obtenerTodos(), key=lambda c: c.getEdad())


#  CLASE: App
class App:
    def __init__(self, rutaCSV: str = "clientes.csv"):
        self.rutaCSV = rutaCSV
        self.servicio: ServicioBusqueda | None = None

    def main(self):
        """Punto de entrada del sistema."""
        print("\n" + "═" * 50)
        print("   SISTEMA DE GESTIÓN DE CLIENTES")
        print("═" * 50)
        self.ejecutar()

    def ejecutar(self):
        """Carga datos e inicia el menú."""
        # ── Cargar CSV ──
        print(f"\n  Cargando: {self.rutaCSV}")
        cargador = CargadorCSV(self.rutaCSV)
        clientes = cargador.cargar()
        print(f"  Registros cargados : {len(clientes)}")
        cargador.mostrarErrores()

        if not clientes:
            print("\n  No hay datos. Verifique el archivo CSV.\n")
            return

        # ── Poblar repositorio ──
        repo = RepositorioClientes()
        for c in clientes:
            repo.agregar(c)

        # ── Crear servicio ──
        self.servicio = ServicioBusqueda(repo)

        # ── Menú ──
        self._menu()

    def _menu(self):
        while True:
            print("\n" + "─" * 50)
            print("  1. Buscar cliente por ID")
            print("  2. Listar clientes por ciudad")
            print("  3. Listar clientes ordenados por edad")
            print("  4. Salir")
            print("─" * 50)

            opcion = input("  Opción: ").strip()

            if opcion == "1":
                self._opcionBuscarId()
            elif opcion == "2":
                self._opcionListarCiudad()
            elif opcion == "3":
                self._opcionOrdenarEdad()
            elif opcion == "4":
                print("\n  ¡Hasta luego!\n")
                break
            else:
                print("  [!] Opción inválida.")

    def _opcionBuscarId(self):
        entrada = input("  Ingrese el ID: ").strip()
        try:
            id_val = int(entrada)
        except ValueError:
            print("  [!] ID debe ser un número entero.")
            return

        cliente = self.servicio.buscarPorId(id_val)
        if cliente:
            print("\n  Cliente encontrado:")
            print(cliente)
        else:
            print(f"  No existe cliente con ID {id_val}.")

    def _opcionListarCiudad(self):
        ciudad = input("  Ingrese la ciudad: ").strip()
        if not ciudad:
            print("  [!] Ciudad no puede estar vacía.")
            return

        resultados = self.servicio.listarPorCiudad(ciudad)
        if resultados:
            print(f"\n  {len(resultados)} cliente(s) en '{ciudad}':")
            print(f"  {'ID':<8} {'Nombre':<28} {'Email':<28} {'Edad'}")
            print("  " + "─" * 70)
            for c in resultados:
                print(f"  {c.getId():<8} {c.getNombre():<28} {c.getEmail():<28} {c.getEdad()}")
        else:
            print(f"  Sin clientes en '{ciudad}'.")

    def _opcionOrdenarEdad(self):
        ordenados = self.servicio.ordenarPorEdad()
        print(f"\n  {len(ordenados)} clientes — menor a mayor edad:\n")
        print(f"  {'ID':<8} {'Nombre':<28} {'Edad':<6} {'Ciudad'}")
        print("  " + "─" * 60)
        for c in ordenados:
            print(f"  {c.getId():<8} {c.getNombre():<28} {c.getEdad():<6} {c.getCiudad()}")



if __name__ == "__main__":
    app = App("clientes.csv")
    app.main()