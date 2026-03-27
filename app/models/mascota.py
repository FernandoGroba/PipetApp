from datetime import date, timedelta


class Mascota:

    
    """
    Representa una mascota del sistema.
    Solo datos + lógica de negocio propia de la entidad.
    """
    DIAS_PIPETA = 30
    def __init__(self, id, usuario_id, especie_id, nombre, raza, peso, ultima_pipeta, creado_en=None):

        self.id = id
        self.usuario_id = usuario_id
        self.especie_id = especie_id
        self.nombre = nombre
        self.raza = raza
        self.peso = peso
        self.ultima_pipeta = ultima_pipeta
        self.creado_en = creado_en


    @property
    def proxima_pipeta(self):
        #Calcula la fecha de la próxima pipeta.
        return self.ultima_pipeta + timedelta(days=self.DIAS_PIPETA) 
    
    @property
    def dias_restantes(self):
        #Días que faltan para la próxima pipeta.
        return (self.proxima_pipeta - date.today()).days

    @property
    def esta_al_dia(self):
        #True si la próxima pipeta aún no venció.
        return self.dias_restantes >= 0
    
    
    def __repr__(self):
        return f'<Mascota {self.nombre}>'
