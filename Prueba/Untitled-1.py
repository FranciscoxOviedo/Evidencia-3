import sqlite3
from datetime import datetime, timedelta, date
import sys
from sqlite3 import Error
import openpyxl

def  Crear_Base_Datos():
    try:    
        with sqlite3.connect("Database.db") as bd:
            cursor = bd.cursor()
            cursor.execute("""CREATE TABLE IF NOT EXISTS Reservaciones (Folio INTEGER PRIMARY KEY AUTOINCREMENT, 
                        IDCliente INTEGER NOT NULL, ClaveSala INTEGER NOT NULL, Nombre TEXT NOT NULL, Turno TEXT NOT NULL, Fecha TIMESTAMP NOT NULL, 
                        FOREIGN KEY (IDCliente) REFERENCES Clientes(IDCliente),
                        FOREIGN KEY (ClaveSala) REFERENCES Salas(ClaveSala));""")
            cursor.execute("CREATE TABLE IF NOT EXISTS Salas (ClaveSala INTEGER PRIMARY KEY AUTOINCREMENT, NombreSala TEXT NOT NULL, Capacidad INTEGER NOT NULL);")
            cursor.execute("CREATE TABLE IF NOT EXISTS Clientes (IDCliente INTEGER PRIMARY KEY AUTOINCREMENT, Nombre TEXT NOT NULL, Telefono TEXT NOT NULL);")
    except sqlite3.Error as e:
        print(f"Error al crear la base de datos: {e}")
    except Exception as e:
        print(f"Error inesperado: {e}")   

def Reservaciones():
    while(True):
        try:
            print("-----RESERVACIONES-----")
            print("1.- Registrar una reservacion")
            print("2.- Modificar descripcion de una reservacion")
            print("3.- Consultar Disponibilidad de una salas para una fecha")
            print("4.- Eliminar una reservacion")
            print("5.- Regresar al menu principal")
            opcion1 = int(input("Ingrese una opcion: "))
            if opcion1 == 1:
                try:
                    clave_cliente = int(input("Ingresa la clave del cliente: "))
                    try:
                        with sqlite3.connect("Database.db") as bd:
                            cursor = bd.cursor()
                            cursor.execute("SELECT * FROM Clientes WHERE IDCliente = ?", (clave_cliente,))
                            cliente = cursor.fetchone()
                            if cliente is None:
                                print("No existe un cliente con esa clave.")
                                continue
                            print(f"Cliente encontrado: {cliente}")
                    except Error as e:
                        print(f"Error de base de datos: {e}")
                        continue
                    except Exception as e:
                        print(f"Error, motivo: {e}")
                        continue
                    nombre_reservacion = input("Ingresa el nombre de la reservacion: ").strip()
                    if not nombre_reservacion:
                        print("El nombre de la reservacion no puede estar vacío.")
                        continue
                    try:
                        clave_sala = int(input("Ingresa la clave de la sala: "))
                    except ValueError:
                        print("Error, ingrese un numero valido")
                        return
                    
                    try:
                        with sqlite3.connect("Database.db") as bd:
                            cursor = bd.cursor()
                            cursor.execute("SELECT * FROM Salas WHERE ClaveSala = ?", (clave_sala,))
                            sala = cursor.fetchone()
                            
                            if sala is None:
                                print("No existe una sala con esa clave.")
                                return
                            
                            print(f"Sala: {sala[1]} - Capacidad: {sala[2]}")
                    except Error as e:
                        print(f"Error de base de datos: {e}")
                        return
                    
                    fecha_reserva = input("Ingresa la fecha de reservación (dd/mm/aaaa): ").strip()
                    try:
                        fecha_dt = datetime.strptime(fecha_reserva, '%d/%m/%Y')
                    except ValueError:
                        print("Formato de fecha no válido. Use dd/mm/aaaa")
                        return
                    
                    fecha_minima = datetime.now() + timedelta(days=2)
                    if fecha_dt < fecha_minima:
                        print("Debes hacer la reservación con al menos 2 días de anticipación.")
                        return
                    
                    turno = input("Ingresa el turno (M=Mañana, V=Vespertino, N=Nocturno): ").strip().upper()
                    if turno not in ['M', 'V', 'N']:
                        print("Turno inválido. Debe ser M, V o N.")
                        return
                    
                    try:
                        with sqlite3.connect("Database.db") as bd:
                            cursor = bd.cursor()
                            cursor.execute("""
                                SELECT COUNT(*) FROM Reservaciones 
                                WHERE ClaveSala = ? AND Fecha = ? AND Turno = ?
                            """, (clave_sala, fecha_dt, turno))
                            
                            count = cursor.fetchone()[0]
                            
                            if count > 0:
                                print("La sala ya está reservada para esa fecha y turno.")
                                return
                            
                            valores = {
                                "idcliente": clave_cliente,
                                "nombre": nombre_reservacion,
                                "clavesala": clave_sala,
                                "fecha": fecha_dt,
                                "turno": turno
                            }
        
                            cursor.execute("""
                                INSERT INTO Reservaciones (IDCliente, Nombre, ClaveSala, Fecha, Turno) 
                                VALUES(:idcliente, :nombre, :clavesala, :fecha, :turno)
                            """, valores)
                            bd.commit()

                            folio_generado = cursor.lastrowid
                            print("\n¡Reservación registrada exitosamente!")
                            print(f"Folio de reservación: {folio_generado}")
                            print(f"Nombre de reservación: {nombre_reservacion}")
                            print(f"Sala: {sala[1]}")
                            print(f"Fecha: {fecha_dt.strftime('%d/%m/%Y')}")
                            print(f"Turno: {turno}")
                    except Error as e:
                        print(f"Error de base de datos: {e}")
                    except Exception as e:
                        print(f"Error: {e}")
                            
                except Error as e:
                        print(f"Error de base de datos: {e}")
                except Exception as e:
                        print(f"Error: {e}")
            elif opcion1 == 2:
                try:
                    folio = int(input("Ingresa el folio de la reservación a modificar: "))
                except ValueError:
                    print("Error, ingrese un numero valido")
                    return
                
                try:
                    with sqlite3.connect("Database.db") as bd:
                        cursor = bd.cursor()
                        cursor.execute("""
                            SELECT r.Folio, r.Nombre, r.Fecha, r.Turno, 
                                c.Nombre, c.Telefono, s.NombreSala, s.Capacidad
                            FROM Reservaciones r
                            JOIN Clientes c ON r.IDCliente = c.IDCliente
                            JOIN Salas s ON r.ClaveSala = s.ClaveSala
                            WHERE r.Folio = ?
                        """, (folio,))
                        
                        reservacion = cursor.fetchone()
                        
                        if reservacion is None:
                            print(f"No existe una reservación con el folio {folio}.")
                            return
                        
                        folio_res, nombre_evento_actual, fecha_res, turno, nombre_cliente, telefono, nombre_sala, capacidad = reservacion
                        
                        try:
                            fecha_dt = datetime.strptime(fecha_res, '%Y-%m-%d %H:%M:%S')
                        except:
                            try:
                                fecha_dt = datetime.strptime(fecha_res, '%Y-%m-%d')
                            except:
                                fecha_dt = datetime.strptime(fecha_res, '%d/%m/%Y')
                        
                        print("\n--- DATOS ACTUALES DE LA RESERVACIÓN ---")
                        print(f"Folio: {folio_res}")
                        print(f"Descripción del evento: {nombre_evento_actual}")
                        print(f"Cliente: {nombre_cliente} - Tel: {telefono}")
                        print(f"Sala: {nombre_sala} (Capacidad: {capacidad})")
                        print(f"Fecha: {fecha_dt.strftime('%d/%m/%Y')}")
                        print(f"Turno: {turno}")
                        print("-----------------------------------------\n")
                        
                        nueva_descripcion = input("Ingresa la nueva descripción del evento (o CANCELAR para volver): ").strip()
                        
                        if nueva_descripcion.upper() == 'CANCELAR':
                            print("Operación cancelada.")
                            return
                        
                        if not nueva_descripcion:
                            print("La descripción no puede estar vacía.")
                            return
                        
                        print(f"\nDescripción actual: {nombre_evento_actual}")
                        print(f"Nueva descripción: {nueva_descripcion}")
                        confirmacion = input("\n¿Confirmas el cambio? (SI/NO): ").strip().upper()
                        
                        if confirmacion != 'SI':
                            print("Operación cancelada. La reservación no fue modificada.")
                            return
                        
                        cursor.execute("""
                            UPDATE Reservaciones 
                            SET Nombre = ? 
                            WHERE Folio = ?
                        """, (nueva_descripcion, folio))
                        
                        bd.commit()
                        
                        print("\nDescripción de la reservación modificada exitosamente.")
                        print(f"Nueva descripción: {nueva_descripcion}")
                        
                except Error as e:
                    print(f"Error de base de datos: {e}")
                except Exception as e:
                    print(f"Error: {e}")
            elif opcion1 == 3:
                fecha_consulta = input("Ingresa la fecha a consultar (dd/mm/aaaa): ").strip()    
                try:
                    fecha_dt = datetime.strptime(fecha_consulta, '%d/%m/%Y')
                except ValueError:
                    print("Formato de fecha no válido. Use dd/mm/aaaa")
                    return
                
                print("\n--- DISPONIBILIDAD DE SALAS ---")
                print(f"Fecha: {fecha_dt.strftime('%d/%m/%Y')}\n")
                
                try:
                    with sqlite3.connect("Database.db") as bd:
                        cursor = bd.cursor()
                        
                        cursor.execute("SELECT ClaveSala, NombreSala FROM Salas")
                        salas = cursor.fetchall()
                        
                        if not salas:
                            print("No hay salas registradas en el sistema.")
                            return
                        
                        turnos = ['M', 'V', 'N']  
                        
                        print(f"{'Clave Sala':<12} {'Nombre Sala':<20} {'Turno':<10} {'Estado':<15}")
                        print("-" * 60)
                        
                        for clave_sala, nombre_sala in salas:
                            for turno in turnos:
                                cursor.execute("""
                                    SELECT COUNT(*) FROM Reservaciones 
                                    WHERE ClaveSala = ? AND Fecha = ? AND Turno = ?
                                """, (clave_sala, fecha_dt, turno))
                                
                                count = cursor.fetchone()[0]
                                estado = "OCUPADO" if count > 0 else "DISPONIBLE"
                                
                                if count == 0:  
                                    print(f"{clave_sala:<12} {nombre_sala:<20} {turno:<10} {estado:<15}")
                        
                        print("\nTurnos: M = Mañana, V = Vespertino, N = Nocturno")
                        
                except Error as e:
                    print(f"Error de base de datos: {e}")
                except Exception as e:
                    print(f"Error: {e}")    
            elif opcion1 == 4:
                
                try:
                    folio = int(input("Ingresa el folio de la reservación a eliminar: "))
                except ValueError:
                    print("Error, ingrese un numero valido")
                    return
                
                try:
                    with sqlite3.connect("Database.db", detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES) as bd:
                        cursor = bd.cursor()
                        cursor.execute("""
                            SELECT r.Folio, r.Nombre, r.Fecha, r.Turno, 
                                c.Nombre, c.Telefono, s.NombreSala, s.Capacidad
                            FROM Reservaciones r
                            JOIN Clientes c ON r.IDCliente = c.IDCliente
                            JOIN Salas s ON r.ClaveSala = s.ClaveSala
                            WHERE r.Folio = ?
                        """, (folio,))
                        
                        reservacion = cursor.fetchone()
                        
                        if reservacion is None:
                            print(f"No existe una reservación con el folio {folio}.")
                            return
                        
                        folio_res, nombre_evento, fecha_res, turno, nombre_cliente, telefono, nombre_sala, capacidad = reservacion
                        
                        if isinstance(fecha_res, str):
                            try:
                                fecha_dt = datetime.strptime(fecha_res, '%Y-%m-%d %H:%M:%S')
                            except ValueError:
                                try:
                                    fecha_dt = datetime.strptime(fecha_res, '%Y-%m-%d')
                                except ValueError:
                                    fecha_dt = datetime.strptime(fecha_res, '%d/%m/%Y')
                        elif isinstance(fecha_res, datetime):
                            fecha_dt = fecha_res
                        else:
                            fecha_dt = datetime.combine(fecha_res, datetime.min.time())
                        
                        print("\n--- DATOS DE LA RESERVACIÓN ---")
                        print(f"Folio: {folio_res}")
                        print(f"Evento: {nombre_evento}")
                        print(f"Cliente: {nombre_cliente} - Tel: {telefono}")
                        print(f"Sala: {nombre_sala} (Capacidad: {capacidad})")
                        print(f"Fecha: {fecha_dt.strftime('%d/%m/%Y')}")
                        print(f"Turno: {turno}")
                        print("--------------------------------\n")
                        
                        fecha_minima = datetime.now() + timedelta(days=3)
                        if fecha_dt < fecha_minima:
                            print("Solo pueden eliminarse reservaciones con al menos 3 días de anticipación.")
                            print(f"La fecha límite para cancelar era: {(fecha_dt - timedelta(days=3)).strftime('%d/%m/%Y')}")
                            return
                        
                        confirmacion = input("¿Estás seguro de que deseas eliminar esta reservación? (SI/NO): ").strip().upper()
                        
                        if confirmacion != 'SI':
                            print("Operación cancelada. La reservación no fue eliminada.")
                            return
                        
                        cursor.execute("DELETE FROM Reservaciones WHERE Folio = ?", (folio,))
                        bd.commit()
                        
                        print("\nReservación eliminada exitosamente.")
                        
                except Error as e:
                    print(f"Error de base de datos: {e}")
                except Exception as e:
                    print(f"Error: {e}")    

            elif opcion1 == 5:
                break
        except ValueError:
            print("Error, ingrese un numero valido")
        
def Reportes():
    while(True):
        try:
            print("-----REPORTES-----")
            print("1.- Reporte en pantalla de reservaciones para una fecha")
            print("2.- Exportar reporte tabular en Excel")
            print("3.- Regresar al menu principal")
            opcion2 = int(input("Ingrese una opcion: "))
            if opcion2 == 1:
                fecha_consulta = input("Ingresa la fecha a consultar (dd/mm/aaaa): ").strip()
                try:
                    fecha_dt = datetime.strptime(fecha_consulta, '%d/%m/%Y')
                except ValueError:
                    print("Formato de fecha no válido. Use dd/mm/aaaa")
                    return
                
                try:
                    with sqlite3.connect("Database.db") as bd:
                        cursor = bd.cursor()
                        cursor.execute("""
                            SELECT r.Folio, r.Nombre, r.Turno, 
                                c.Nombre, c.Telefono, 
                                s.NombreSala, s.Capacidad
                            FROM Reservaciones r
                            JOIN Clientes c ON r.IDCliente = c.IDCliente
                            JOIN Salas s ON r.ClaveSala = s.ClaveSala
                            WHERE r.Fecha = ?
                            ORDER BY r.Turno, s.NombreSala
                        """, (fecha_dt,))
                        
                        reservaciones = cursor.fetchall()
                        
                        if not reservaciones:
                            print(f"\nNo hay reservaciones para la fecha {fecha_dt.strftime('%d/%m/%Y')}.")
                            return
                        
                        print(f"\n{'='*120}")
                        print(f"REPORTE DE RESERVACIONES - FECHA: {fecha_dt.strftime('%d/%m/%Y')}")
                        print(f"{'='*120}")
                        print(f"{'Folio':<8} {'Evento':<25} {'Turno':<8} {'Cliente':<20} {'Teléfono':<15} {'Sala':<20} {'Capacidad':<10}")
                        print(f"{'-'*120}")
                        
                        for folio, evento, turno, cliente, telefono, sala, capacidad in reservaciones:
                            turno_texto = {'M': 'Mañana', 'V': 'Vespertino', 'N': 'Nocturno'}.get(turno, turno)
                            print(f"{folio:<8} {evento:<25} {turno_texto:<8} {cliente:<20} {telefono:<15} {sala:<20} {capacidad:<10}")
                        
                        print(f"{'-'*120}")
                        print(f"Total de reservaciones: {len(reservaciones)}")
                        print(f"{'='*120}\n")                       
                except Error as e:
                    print(f"Error de base de datos: {e}")
                except Exception as e:
                    print(f"Error: {e}")
            elif opcion2 == 2:
                fecha_consulta = input("Ingresa la fecha a consultar (dd/mm/aaaa): ").strip()
                try:
                    fecha_dt = datetime.strptime(fecha_consulta, '%d/%m/%Y')
                except ValueError:
                    print("Formato de fecha no válido. Use dd/mm/aaaa")
                    return
                
                try:
                    with sqlite3.connect("Database.db") as bd:
                        cursor = bd.cursor()
                        cursor.execute("""
                            SELECT r.Folio, r.Nombre, r.Turno, 
                                c.Nombre, c.Telefono, 
                                s.NombreSala, s.Capacidad
                            FROM Reservaciones r
                            JOIN Clientes c ON r.IDCliente = c.IDCliente
                            JOIN Salas s ON r.ClaveSala = s.ClaveSala
                            WHERE r.Fecha = ?
                            ORDER BY r.Turno, s.NombreSala
                        """, (fecha_dt,))
                        
                        reservaciones = cursor.fetchall()
                        
                        if not reservaciones:
                            print(f"\nNo hay reservaciones para la fecha {fecha_dt.strftime('%d/%m/%Y')}.")
                            return
                        
                        libro = openpyxl.Workbook()
                        hoja = libro.active
                        hoja.title = "Reservaciones"
                        
                        encabezados = ["Folio", "Evento", "Turno", "Cliente", "Teléfono", "Sala", "Capacidad"]
                        hoja.append(encabezados)
                        
                        for fila in reservaciones:
                            folio, evento, turno, cliente, telefono, sala, capacidad = fila
                            turno_texto = {'M': 'Mañana', 'V': 'Vespertino', 'N': 'Nocturno'}.get(turno, turno)
                            hoja.append([folio, evento, turno_texto, cliente, telefono, sala, capacidad])
                        
                        for columna in hoja.columns:
                            max_length = 0
                            columna_letter = openpyxl.utils.get_column_letter(columna[0].column)
                            for cell in columna:
                                try:
                                    if cell.value:
                                        max_length = max(max_length, len(str(cell.value)))
                                except:
                                    pass
                            adjusted_width = (max_length + 2)
                            hoja.column_dimensions[columna_letter].width = adjusted_width
                        
                        nombre_archivo = f"Reporte_Reservaciones_{fecha_dt.strftime('%d_%m_%Y')}.xlsx"
                        libro.save(nombre_archivo)
                        
                        print(f"\nReporte exportado exitosamente a '{nombre_archivo}'.")
                except Error as e:
                    print(f"Error de base de datos: {e}")
                except Exception as e:
                    print(f"Error: {e}")
            elif opcion2 == 3:
                break
        except ValueError:
            print("Error, ingrese un numero valido")
        
def Registrar_Cliente():
    while(True):
        Usuario = input("Ingresa el nombre del usuario. (Teclea SALIR para regresar al menú principal): ").strip()
        if Usuario.upper() == 'SALIR':
            return
        if not Usuario:
            print("El nombre del usuario no puede estar vacío.")
            continue
        
        Telefono = input("Ingresa el teléfono del usuario: ")
        if not Telefono:
            print("El teléfono no puede estar vacío.")
            continue

        try:
            with sqlite3.connect("Database.db") as bd:
                cursor = bd.cursor()
                valores = {"nombre": Usuario, "telefono": Telefono}
                cursor.execute("INSERT INTO Clientes (Nombre, Telefono) VALUES(:nombre, :telefono)", valores)
                bd.commit()                
                clave_generada = cursor.lastrowid
                
                print("Usuario ha registrado")
                print(f"Tu clave de usuario es: {clave_generada}")
        except Error as e:
            print(f"Error de base de datos: {e}")
        except Exception as e:
            print(f"Error, motivo: {e}")

def Registrar_Sala():
    while(True):
        NombreSala = input("Ingresa el nombre de la sala. (Teclea SALIR para regresar al menú principal): ").strip()
        if NombreSala.upper() == 'SALIR':
            return
        if not NombreSala:
            print("El nombre de la sala no puede estar vacío.")
            continue
        
        try:
            Capacidad = int(input("Ingresa la capacidad de la sala: "))
            if Capacidad <= 0:
                print("La capacidad debe ser un número positivo.")
                continue
        except ValueError:
            print("Error, ingrese un numero valido")
            continue

        try:
            with sqlite3.connect("Database.db") as bd:
                cursor = bd.cursor()
                valores = {"nombresala": NombreSala, "capacidad": Capacidad}
                cursor.execute("INSERT INTO Salas (NombreSala, Capacidad) VALUES(:nombresala, :capacidad)", valores)
                bd.commit()                
                clave_generada = cursor.lastrowid
                
                print("Sala ha sido registrada")
                print(f"Tu clave de sala es: {clave_generada}")
        except Error as e:
            print(f"Error de base de datos: {e}")
        except Exception as e:
            print(f"Error, motivo: {e}")

if __name__ == "__main__":
    Crear_Base_Datos()
    while(True):
        try:
            print("-----MENU PRINCIPAL-----")
            print("1.- Reservaciones")
            print("2.- Reportes")
            print("3.- Registrar una sala")
            print("4.- Registrar un cliente")
            print("5.- Salir")
            opcion = int(input("Ingrese una opcion: "))
            if opcion == 1:
                Reservaciones()
            elif opcion == 2:
                Reportes()
            elif opcion == 3:
                Registrar_Sala()
            elif opcion == 4:
                Registrar_Cliente()
            elif opcion == 5:
                print("Saliendo del programa...")
                break
        except ValueError:
            print("Error, ingrese un numero valido")