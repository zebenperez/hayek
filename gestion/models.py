from django.conf import settings
from django.contrib.auth.models import User, Group
from django.db import models
from django.utils.translation import gettext_lazy as _ 
from django.utils import timezone

from datetime import datetime, time
from hayek.commons import get_random_str


def sub_hours(hour1, hour2):
    """
    Resta dos objetos time y devuelve la diferencia como timedelta
    """
    now = datetime.now().date()

    datetime1 = datetime.combine(now, hour1)
    datetime2 = datetime.combine(now, hour2)

    diff = datetime1 - datetime2
    return int(diff.total_seconds() / 60)

def hours_mins(minutes):
    hours=0
    if minutes > 59:
        hours += minutes // 60
        minutes = minutes % 60
    return hours, minutes

'''
    CARS
'''
class Car(models.Model):
    plate = models.CharField(max_length=255, verbose_name = _('Matrícula'), default="")
    name = models.CharField(max_length=255, verbose_name = _('Nombre'), default="")

    class Meta:
        verbose_name = _('Coche')
        verbose_name_plural = _('Coches')

'''
    EMPLOYEE
'''
class Employee(models.Model):
    pin = models.CharField(max_length=20, verbose_name = _('PIN'), default="")
    dni = models.CharField(max_length=20, verbose_name = _('DNI'), default="")
    name = models.CharField(max_length=200, verbose_name = _('Razón Social'), default="")
    phone = models.CharField(max_length=50, verbose_name = _('Teléfono de contacto'), null=True, default = '0000000000')
    email = models.EmailField(verbose_name = _('Email de contacto'), default="", null=True)
    user = models.OneToOneField(User, verbose_name='Usuario', on_delete=models.CASCADE, null=True, blank=True, related_name='employee')

    def __str__(self):
        return self.name

    def save_user(self):
        if self.user == None:
            self.user = User.objects.create_user(username=self.email, email=self.email)
            self.save()
            group = Group.objects.get(name='employees') 
            group.user_set.add(self.user)
        else:
            self.user.username = self.email
            self.user.save()

    def clients(self):
        dic = {}
        for item in self.timetables.all():
            if item.client.name not in dic.keys():
                dic[item.client.name] = []
            dic[item.client.name].append({"day":item.week_day, "ini":item.ini, "end":item.end, "id":item.id, "client":item.client.id})
        return dic

    def client_list(self, qr_access=""):
        if qr_access != "":
            return self.timetables.filter(client__qr_access=qr_access).order_by("client").distinct("client")
        return self.timetables.all().order_by("client").distinct("client")

    def get_services_today(self):
        ini = datetime.today().replace(hour=0, minute=0)
        end = ini.replace(hour=23, minute=59)
        return Service.objects.filter(employee=self, date__range=(ini, end))

    def get_budgets_today(self):
        ini = datetime.today().replace(hour=0, minute=0)
        end = ini.replace(hour=23, minute=59)
        return Budget.objects.filter(employee=self, date__range=(ini, end))

    class Meta:
        verbose_name = _('Empleado')
        verbose_name_plural = _('Empleados')
        ordering = ["name"]

class EmployeeCar(models.Model):
    km = models.FloatField(verbose_name = _('Kilómetros'), default=0)
    date = models.DateField(verbose_name = _('Fecha'), default=timezone.now)
    car = models.ForeignKey(Car, verbose_name=_('Coche'), on_delete=models.SET_NULL, null=True, related_name="employees")
    employee = models.ForeignKey(Employee, verbose_name=_('Empleado'), on_delete=models.SET_NULL, null=True, related_name="cars")

    #def __str__(self):
    #    return self.name

    class Meta:
        verbose_name = _('Coche empleado')
        verbose_name_plural = _('Coches empleado')

class EmployeeCarGas(models.Model):
    km = models.FloatField(verbose_name = _('Kilómetros'), default=0)
    date = models.DateField(verbose_name = _('Fecha'), default=timezone.now)
    amount = models.FloatField(verbose_name = _('Cantidad'), default=0)
    employeecar = models.ForeignKey(EmployeeCar, verbose_name=_(''), on_delete=models.SET_NULL, null=True, related_name="car_gas")

    #def __str__(self):
    #    return self.name

    class Meta:
        verbose_name = _('Gasolina')
        verbose_name_plural = _('Gasolina')


'''
    CLIENTS
'''
def upload_form_qr(instance, filename):
    ascii_filename = str(filename.encode('ascii', 'ignore'))
    instance.filename = ascii_filename
    folder = "clients/qr/%s" % (instance.id)
    return '/'.join(['%s' % (folder), datetime.now().strftime("%Y%m%d%H%M%S") + ascii_filename])

class Client(models.Model):
    qr_access = models.BooleanField(default=False, verbose_name=_('Acceso QR'));
    inactive = models.BooleanField(default=False, verbose_name=_('Desactivado'));
    code = models.CharField(max_length=200, verbose_name = _('Code'), default="")
    name = models.CharField(max_length=200, verbose_name = _('Razón Social'), default="")
    phone = models.CharField(max_length=50, verbose_name = _('Teléfono de contacto'), null=True, default='0000000000')
    email = models.EmailField(verbose_name = _('Email de contacto'), default="", null=True)
    address = models.TextField(verbose_name = _('Dirección'), null=True, default='')
    observations = models.TextField(verbose_name = _('Observaciones'), null=True, default='')
    qr = models.ImageField(upload_to=upload_form_qr, blank=True, verbose_name="QR", help_text="Select file to upload")

    def __str__(self):
        return self.name

    def assigned_work(self):
        item_list = self.timetables.filter(client__id=self.id)
        mins = 0
        for item in item_list:
            try:
                mins += sub_hours(item.end, item.ini)
            except Exception as e:
                mins += 0
        return hours_mins(mins)
 
    class Meta:
        verbose_name = _('Cliente')
        verbose_name_plural = _('Clientes')

class ClientTimetable(models.Model):
    day = models.IntegerField(verbose_name = _('Día'), default=0)
    ini = models.TimeField(max_length=10, verbose_name = _('Hora de inicio'), default=time(8,0,0))
    end = models.TimeField(max_length=10, verbose_name = _('Hora de fin'), default=time(8,0,0))
    client = models.ForeignKey(Client,verbose_name=_('Cliente'),on_delete=models.SET_NULL,null=True,related_name="timetables")
    employee = models.ForeignKey(Employee,verbose_name=_('Empleado'),on_delete=models.SET_NULL,null=True,related_name="timetables")

    #def __str__(self):
    #    return self.name

    @property
    def week_day(self):
        wd = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
        return wd[self.day]

    class Meta:
        verbose_name = _('Horario')
        verbose_name_plural = _('Horarios')
        ordering = ["day",]

'''
    SERVICES TYPE
'''
class ServiceType(models.Model):
    code = models.CharField(max_length=50, verbose_name = _('Código'), default="")
    name = models.CharField(max_length=255, verbose_name = _('Nombre'), default="")

    class Meta:
        verbose_name = _('Tipo de servicio')
        verbose_name_plural = _('Tipos de servicios')

'''
    CLIENTS CONTRACTS
'''
class ClientContract(models.Model):
    code = models.CharField(max_length=50, verbose_name = _('Código'), default="")
    porta = models.IntegerField(verbose_name = _('Portacebos'), default=0)
    porta_ext = models.IntegerField(verbose_name = _('Portacebos Externos'), default=0)
    ini = models.DateField(max_length=10, verbose_name = _('Hora de inicio'), default=timezone.now)
    end = models.DateField(max_length=10, verbose_name = _('Hora de fin'), default=timezone.now)
    client = models.ForeignKey(Client,verbose_name=_('Cliente'),on_delete=models.SET_NULL,null=True,related_name="contracts")

    #def __str__(self):
    #    return self.name

    def get_service_value(self, service):
        ccst = ClientContractServiceType.objects.filter(contract=self, service_type=service).first()
        return 0 if ccst == None else ccst.services

    class Meta:
        verbose_name = _('Contrato')
        verbose_name_plural = _('Contratos')
        ordering = ["-ini",]

#class ClientContractServiceType(models.Model):
#    services = models.IntegerField(verbose_name = _('Número de servicios'), default=0)
#    contract = models.ForeignKey(ClientContract,verbose_name=_('Contrato Cliente'),on_delete=models.SET_NULL,null=True,related_name="service_types")
#    service_type = models.ForeignKey(ServiceType,verbose_name=_('Tipo de servicio'),on_delete=models.SET_NULL,null=True,related_name="client_contracts")
#
#    #def __str__(self):
#    #    return self.name
#
#    def create_services(self):
#        ini = self.contract.ini
#        end = self.contract.end
#        if isinstance(ini, str):
#            ini = datetime.datetime.strptime(ini, "%Y-%m-%d")
#        if isinstance(end, str):
#            end = datetime.datetime.strptime(end, "%Y-%m-%d")
#
#        delta = end - ini
#        step = delta / (self.services)
#        for i in range(self.services):
#            date = ini + i * step
#            #print(f'client={self.contract.client}, ini_date={date}, end_date={date}, service_type={self.service_type}')
#            s = Service.objects.create(client=self.contract.client, contract=self.contract, date=date, service_type=self.service_type)
#            #s = Service.objects.create(client=self.contract.client, contract=self.contract, ini_date=date, end_date=date, service_type=self.service_type)
#
#    def get_services(self):
#        return Service.objects.filter(contract=self.contract, service_type=self.service_type, date__range=(self.contract.ini,self.contract.end)).order_by("id")
#        #return Service.objects.filter(contract=self.contract, service_type=self.service_type, ini_date__range=(self.contract.ini,self.contract.end)).order_by("id")
#
#    class Meta:
#        verbose_name = _('Servicio del contrato')
#        verbose_name_plural = _('Servicios del Contrato')
#

'''
    SERVICES 
'''
class Infestation(models.Model):
    code = models.CharField(max_length=50, verbose_name = _('Código'), default="")
    name = models.CharField(max_length=255, verbose_name = _('Nombre'), default="")

    class Meta:
        verbose_name = _('Plaga')
        verbose_name_plural = _('Plagas')

class Biocide(models.Model):
    code = models.CharField(max_length=50, verbose_name = _('Código'), default="")
    name = models.CharField(max_length=255, verbose_name = _('Nombre'), default="")

    class Meta:
        verbose_name = _('Biocida')
        verbose_name_plural = _('Biocidas')

class BiocideType(models.Model):
    code = models.CharField(max_length=50, verbose_name = _('Código'), default="")
    name = models.CharField(max_length=255, verbose_name = _('Nombre'), default="")

    class Meta:
        verbose_name = _('Tipo de biocida')
        verbose_name_plural = _('Tipos de biocidas')

class BiocideWarning(models.Model):
    code = models.CharField(max_length=50, verbose_name = _('Código'), default="")
    name = models.CharField(max_length=255, verbose_name = _('Nombre'), default="")

    class Meta:
        verbose_name = _('Peligrosidad')
        verbose_name_plural = _('Peligrosidad')

def upload_sign(instance, filename):
    ascii_filename = str(filename.encode('ascii', 'ignore'))
    instance.filename = ascii_filename
    folder = "signatures/%s" % (instance.id)
    return '/'.join(['%s' % (folder), datetime.now().strftime("%Y%m%d%H%M%S") + ascii_filename])

def get_service_code():
    return get_random_str(12)

class Service(models.Model):
    deleted = models.BooleanField(default=False, verbose_name=_('Borrado'), null=True);
    date = models.DateTimeField(default=timezone.now, null=True, verbose_name=_('Fecha'))
    #code = models.CharField(max_length=12, verbose_name=_('Código'), default=get_service_code)
    #ini_date = models.DateTimeField(default=timezone.now, null=True, verbose_name=_('Inicio'))
    #end_date = models.DateTimeField(default=timezone.now, null=True, verbose_name=_('Fin'))
    place_notes = models.TextField(verbose_name = _('Notas'), null=True, default='')
    clean_notes = models.TextField(verbose_name = _('Notas del empleado'), null=True, default='')
    sign = models.ImageField(upload_to=upload_sign, blank=True, verbose_name="Firma", help_text="Select file to upload")

    #infestation = models.ForeignKey(Infestation, verbose_name=_('Agente a combatir'), on_delete=models.SET_NULL, null=True)
    #service_type = models.ForeignKey(ServiceType, verbose_name=_('Tipo de servicio'), on_delete=models.SET_NULL, null=True)
    client = models.ForeignKey(Client, verbose_name=_('Cliente'), on_delete=models.SET_NULL, null=True, related_name="services")
    contract = models.ForeignKey(ClientContract,verbose_name=_('Contrato'),on_delete=models.SET_NULL,null=True,related_name="services")
    employee = models.ForeignKey(Employee,verbose_name=_('Empleado'),on_delete=models.SET_NULL,null=True,related_name="services")

    def type_ids(self):
        return [item.service_type.id for item in self.types.all() if item.service_type != None]

    def infestation_ids(self):
        return [item.infestation.id for item in self.infestations.all() if item.infestation != None]

    def bio_ids(self):
        return [item.biocide.id for item in self.biocides.all() if item.biocide != None]

    def bio_type_ids(self):
        return [item.biocide_type.id for item in self.biocides_types.all() if item.biocide_type != None]

    def bio_warn_ids(self):
        return [item.biocide_warning.id for item in self.biocides_warnings.all() if item.biocide_warning != None]

    def remove_related(self):
        self.types.all().delete()
        self.infestations.all().delete()
        self.biocides.all().delete()
        self.biocides_types.all().delete()
        self.biocides_warnings.all().delete()

    class Meta:
        verbose_name = _('Servicio')
        verbose_name_plural = _('Servicios')
        ordering = ["date"]

class ServiceSType(models.Model):
    service_type = models.ForeignKey(ServiceType, verbose_name=_('Tipo'),on_delete=models.SET_NULL, null=True, related_name="services")
    service = models.ForeignKey(Service, verbose_name=_('Servicio'), on_delete=models.CASCADE, null=True, related_name="types")

    class Meta:
        verbose_name = _('Tipo de servicio')
        verbose_name_plural = _('Tipos de servicio')

class ServiceInfestation(models.Model):
    infestation = models.ForeignKey(Infestation, verbose_name=_('Plaga'),on_delete=models.SET_NULL,null=True,related_name="services")
    service = models.ForeignKey(Service, verbose_name=_('Servicio'), on_delete=models.CASCADE, null=True, related_name="infestations")

    class Meta:
        verbose_name = _('Plaga')
        verbose_name_plural = _('Plagas')

class ServiceBiocide(models.Model):
    biocide = models.ForeignKey(Biocide, verbose_name=_('Biocida'), on_delete=models.SET_NULL, null=True, related_name="services")
    service = models.ForeignKey(Service, verbose_name=_('Servicio'), on_delete=models.CASCADE, null=True, related_name="biocides")

    class Meta:
        verbose_name = _('Servicio Biocida')
        verbose_name_plural = _('Servicios Biocidas')

class ServiceBiocideType(models.Model):
    biocide_type = models.ForeignKey(BiocideType, verbose_name=_('Tipo biocida'), on_delete=models.SET_NULL, null=True, related_name="services")
    service = models.ForeignKey(Service, verbose_name=_('Servicio'), on_delete=models.CASCADE, null=True,related_name="biocides_types")

    class Meta:
        verbose_name = _('Servicio Tipo Biocida')
        verbose_name_plural = _('Servicios Tipos Biocidas')

class ServiceBiocideWarning(models.Model):
    biocide_warning = models.ForeignKey(BiocideWarning, verbose_name=_('Peligrosidad'), on_delete=models.SET_NULL, null=True, related_name="services")
    service = models.ForeignKey(Service, verbose_name=_('Servicio'), on_delete=models.CASCADE, null=True, related_name="biocides_warnings")

    class Meta:
        verbose_name = _('Servicio Peligrosidad')
        verbose_name_plural = _('Servicios Peligrosidad')


'''
    Incidents
'''
class Incident(models.Model):
    closed = models.BooleanField(default=False, verbose_name = _('Estado'))
    code = models.CharField(max_length=10, verbose_name=_('Código'))
    subject = models.CharField(max_length=255, verbose_name=_('Asunto'))
    description = models.TextField(verbose_name=_('Descripción'), default='', blank=True, null=True)
    creation_date = models.DateTimeField(default=timezone.now, verbose_name=_('Creado el'))
    closed_date = models.DateTimeField(default=datetime.max, blank=True, null=True, verbose_name=_('Cerrado el'))

    owner = models.ForeignKey(User, on_delete=models.CASCADE, blank=False, null=False, verbose_name=_('Creada por'))

    @property
    def employee(self):
        return Employee.objects.filter(user=self.owner).first()

    class Meta:
        verbose_name = _('Incidente')
        verbose_name_plural = _('Incidentes')
        ordering = ['-creation_date']

    def __str__(self):
        return self.subject

'''
    Items
'''
class Item(models.Model):
    amount = models.IntegerField(verbose_name=_('Stock'), default=0)
    name = models.CharField(max_length=255, verbose_name=_('Nombre'), default='')
    description = models.TextField(verbose_name=_('Descripción'), default='', blank=True, null=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = _('Material')
        verbose_name_plural = _('Materiales')
        ordering = ['name']

'''
    Budget
'''
class Budget(models.Model):
    duration = models.CharField(max_length=255, verbose_name=_('Nombre'), default='')
    amount = models.FloatField(verbose_name=_('Importe'), default=0)
    date = models.DateTimeField(default=timezone.now, null=True, verbose_name=_('Fecha'))

    #service_type = models.ForeignKey(ServiceType,verbose_name=_('Tipo de servicio'),on_delete=models.SET_NULL,null=True)
    client = models.ForeignKey(Client,verbose_name=_('Cliente'),on_delete=models.SET_NULL,null=True,related_name="budgets")
    employee = models.ForeignKey(Employee,verbose_name=_('Empleado'),on_delete=models.SET_NULL,null=True,related_name="budgets")

    def __str__(self):
        return self.name

    def service_ids(self):
        return [item.service_type.id for item in self.services.all() if item.service_type != None]

    class Meta:
        verbose_name = _('Contrato')
        verbose_name_plural = _('Contratos')
        ordering = ['-id']

class BudgetServiceType(models.Model):
    service_type = models.ForeignKey(ServiceType, verbose_name=_('Tipo'),on_delete=models.SET_NULL, null=True, related_name="budgets")
    budget = models.ForeignKey(Budget, verbose_name=_('Presupuesto'), on_delete=models.CASCADE, null=True, related_name="services")

    class Meta:
        verbose_name = _('Tipo de servicio presupuesto')
        verbose_name_plural = _('Tipos de servicio presupuesto')


