from django.conf import settings
from django.core.files.base import ContentFile
from django.db.models import Q
from django.db.models import CharField
from django.contrib.postgres.lookups import Unaccent
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.urls import reverse
from django.template.loader import render_to_string
from weasyprint import HTML

from zoneinfo import ZoneInfo
from datetime import datetime, timedelta
import calendar
import os, csv

from hayek.decorators import group_required
from hayek.commons import get_float, get_int, get_or_none, get_param, get_session, set_session, show_exc, generate_qr, csv_export
from hayek.commons import get_local_date, get_random_str
from .models import *
from .email_lib import send_budget_email, send_service_email

CharField.register_lookup(Unaccent)
ACCESS_PATH="{}/gestion/assistances/client/".format(settings.MAIN_URL)


def init_session_date(request, key):
    #if not key in request.session:
    set_session(request, key, datetime.now().strftime("%Y-%m-%d"))

'''
    SERVICES
'''
def get_services(request, deleted=False):
    value = get_session(request, "s_name")
    s_type = get_session(request, "s_type")
    status = get_session(request, "s_status")
    charged = get_session(request, "s_charged")
    value = get_session(request, "s_name")
    i_date = datetime.strptime("{} 00:00".format(get_session(request, "s_idate")), "%Y-%m-%d %H:%M")
    e_date = datetime.strptime("{} 23:59".format(get_session(request, "s_edate")), "%Y-%m-%d %H:%M")

    #kwargs = {"ini_date__gte": i_date, "ini_date__lte": e_date, 'deleted': deleted}
    kwargs = {"date__gte": i_date, "date__lte": e_date, 'deleted': deleted}
    if value != "":
        kwargs["employee__name__icontains"] = value
    if s_type != "":
        kwargs["service_type__id"] = s_type
    if status != "":
        kwargs["status__id"] = status
    if charged == "0":
        kwargs["charged"] = False
    if charged == "1":
        kwargs["charged"] = True

    #print(kwargs)
    return Service.objects.filter(**kwargs).order_by("-date")

@group_required("admins",)
def index(request):
    init_session_date(request, "s_idate")
    init_session_date(request, "s_edate")
    context = {
        "item_list": get_services(request), 
        #"notes": get_notes(request), 
        "type_list": ServiceType.objects.all(), 
        "infestation_list": Infestation.objects.all()
    }
    return render(request, "index.html", context)

@group_required("admins",)
def services_list(request):
    deleted = True if get_param(request.GET, "deleted") == "True" else False
    return render(request, "services-list.html", {"item_list": get_services(request, deleted)})

@group_required("admins",)
def services_search(request):
    set_session(request, "s_name", get_param(request.GET, "s_name"))
    set_session(request, "s_idate", get_param(request.GET, "s_idate"))
    set_session(request, "s_edate", get_param(request.GET, "s_edate"))
    set_session(request, "s_type", get_param(request.GET, "s_type"))
    set_session(request, "s_status", get_param(request.GET, "s_status"))
    set_session(request, "s_charged", get_param(request.GET, "s_charged"))
    return render(request, "services-list.html", {"item_list": get_services(request)})

@group_required("admins",)
def services_view(request):
    obj = get_or_none(Service, get_param(request.GET, "obj_id"))
    return render(request, "services-view.html", {"obj": obj})

@group_required("admins",)
def services_form(request):
    obj = get_or_none(Service, get_param(request.GET, "obj_id"))
    contract = get_param(request.GET, "contract")
    context = {
        'obj':obj, 
        'type_list': ServiceType.objects.all(), 
        'infestation_list': Infestation.objects.all(), 
        'client_list': Client.objects.all(), 
        'emp_list': Employee.objects.all(), 
        'bio_list': Biocide.objects.all(), 
        'bio_type_list': BiocideType.objects.all(), 
        'bio_warn_list': BiocideWarning.objects.all(), 
        'contract': contract
    }
    return render(request, "services-form.html", context)

@group_required("admins",)
def services_form_save(request):
    obj = get_or_none(Service, get_param(request.GET, "obj_id"))
    if obj == None:
        obj = Service.objects.create()
    client = get_or_none(Client, get_param(request.GET, "client"))
    emp = get_or_none(Employee, get_param(request.GET, "employee"))
    charged = get_param(request.GET, "charged")
    date = get_param(request.GET, "date")
    time = get_param(request.GET, "time")
    contract = get_param(request.GET, "contract")

    try:
        obj.date = get_local_date(date, time)
    except Exception as e:
        print(e)
    obj.client = client
    obj.employee = emp
    obj.save()

    obj.remove_related()
    for key in request.GET.keys():
        if key.startswith("type-"):
            service_type = get_or_none(ServiceType, key.split("-")[1])
            ServiceSType.objects.create(service_type=service_type, service=obj)
        if key.startswith("inf-"):
            infestation = get_or_none(Infestation, key.split("-")[1])
            ServiceInfestation.objects.create(infestation=infestation, service=obj)
        if key.startswith("bio-"):
            biocide = get_or_none(Biocide, key.split("-")[1])
            ServiceBiocide.objects.create(biocide=biocide, service=obj)
        if key.startswith("biotype-"):
            biocide_type = get_or_none(BiocideType, key.split("-")[1])
            ServiceBiocideType.objects.create(biocide_type=biocide_type, service=obj)
        if key.startswith("biowarn-"):
            biocide_warn = get_or_none(BiocideWarning, key.split("-")[1])
            ServiceBiocideWarning.objects.create(biocide_warning=biocide_warn, service=obj)

    if contract != "":
        context = {"item": obj.contract, "service_list": ServiceType.objects.all()}
        return render(request, "clients/contracts/clients-contracts-body.html", context)
    return render(request, "services-list.html", {"item_list": get_services(request)})

@group_required("admins",)
def services_remove(request):
    obj = get_or_none(Service, request.GET["obj_id"])
    if obj != None:
        obj.delete()
    return render(request, "services-list.html", {"item_list": get_services(request)})

@group_required("admins",)
def services_remove_soft(request):
    obj = get_or_none(Service, request.GET["obj_id"]) if "obj_id" in request.GET else None
    if obj != None:
        obj.deleted = True
        obj.save()
    return render(request, "services-list.html", {"item_list": get_services(request)})

def generate_service_pdf(request, obj):
    html_string = render_to_string("services-print.html", {"obj": obj, "date": datetime.today()})
    html = HTML(string=html_string, base_url=request.build_absolute_uri())
    pdf_bytes = html.write_pdf()
    return pdf_bytes

@group_required("admins",)
def services_print(request, obj_id):
    obj = get_or_none(Service, obj_id)
        
    pdf_bytes = generate_service_pdf(request, obj)

    response = HttpResponse(pdf_bytes, content_type='application/pdf')
    response['Content-Disposition'] = 'inline; filename="certificado.pdf"'

    return response

def services_email(request, obj_id):
    try:
        obj = get_or_none(Service, obj_id)
        pdf_bytes = generate_service_pdf(request, obj)
        body = "Adjuntamos su certificado en formato PDF.\nGracias por contactarnos."
        send_service_email("Certificado Hayek", body, obj.client.email, pdf_bytes)
        return render(request, "services-email.html", {"obj": obj})
    except Exception as e:
        return render(request, "error_exception.html", {'exc':show_exc(e)})


'''
    EMPLOYEES
'''
def get_employees(request):
    search_value = get_session(request, "s_emp_name")
    search_comp = get_session(request, "s_emp_comp")
    kwargs = {}
    if search_value != "" or search_comp != "":
        if search_value != "":
            kwargs["name__unaccent__icontains"] = search_value
        if search_comp != "":
            kwargs["timetables__client__name__unaccent__icontains"] = search_comp
        return Employee.objects.filter(**kwargs)
    return Employee.objects.all()

@group_required("admins",)
def employees(request):
    init_session_date(request, "s_emp_idate")
    init_session_date(request, "s_emp_edate")
    return render(request, "employees/employees.html", {"items": get_employees(request)})

@group_required("admins",)
def employees_list(request):
    return render(request, "employees/employees-list.html", {"items": get_employees(request)})

@group_required("admins",)
def employees_search(request):
    set_session(request, "s_emp_name", get_param(request.GET, "s_emp_name"))
    set_session(request, "s_emp_comp", get_param(request.GET, "s_emp_comp"))
    set_session(request, "s_emp_idate", get_param(request.GET, "s_emp_idate"))
    set_session(request, "s_emp_edate", get_param(request.GET, "s_emp_edate"))
    return render(request, "employees/employees-list.html", {"items": get_employees(request)})

@group_required("admins",)
def employees_form(request):
    obj_id = get_param(request.GET, "obj_id")
    obj = get_or_none(Employee, obj_id)
    if obj == None:
        obj = Employee.objects.create()
    return render(request, "employees/employees-form.html", {'obj': obj, 'client_list': Client.objects.all()})

@group_required("admins",)
def employees_remove(request):
    obj = get_or_none(Employee, request.GET["obj_id"]) if "obj_id" in request.GET else None
    if obj != None:
        if obj.user != None:
            obj.user.delete()
        obj.delete()
    return render(request, "employees/employees-list.html", {"items": get_employees(request)})

@group_required("admins",)
def employees_save_email(request):
    try:
        obj = get_or_none(Employee, get_param(request.GET, "obj_id"))
        obj.email = get_param(request.GET, "value")
        obj.save()
        obj.save_user()
        return HttpResponse("Saved!")
    except Exception as e:
        return HttpResponse("Error: {}".format(e))

@group_required("admins",)
def employees_cars(request, obj_id):
    obj = get_or_none(Employee, obj_id) 
    return render(request, "employees/cars/cars.html", {"obj": obj})

@group_required("admins",)
def employees_cars_list(request):
    obj = get_or_none(Employee, get_param(request.GET, "obj_id")) 
    return render(request, "employees/cars/cars-list.html", {"obj": obj})

@group_required("admins",)
def employees_cars_form(request):
    obj = get_or_none(EmployeeCar, get_param(request.GET, "obj_id"))
    emp = get_or_none(Employee, get_param(request.GET, "employee"))
    #if obj == None:
    #    obj = EmployeeCar.objects.create(employee = emp)
    return render(request, "employees/cars/cars-form.html", {'obj': obj, 'employee': emp, 'car_list': Car.objects.all()})

@group_required("admins",)
def employees_cars_remove(request):
    obj = get_or_none(EmployeeCar, request.GET["obj_id"]) if "obj_id" in request.GET else None
    if obj != None:
        emp = obj.employee
        obj.delete()
    return render(request, "employees/cars/cars-list.html", {"obj": emp})

@group_required("admins",)
def employees_cars_gas_form(request):
    obj = get_or_none(EmployeeCar, get_param(request.GET, "obj_id"))
    return render(request, "employees/cars/cars-gas-form.html", {'obj': obj,})

@group_required("admins",)
def employees_cars_gas_remove(request):
    obj = get_or_none(EmployeeCarGas, request.GET["obj_id"]) if "obj_id" in request.GET else None
    if obj != None:
        emp = obj.employeecar.employee
        obj.delete()
    return render(request, "employees/cars/cars-list.html", {"obj": emp})


'''
    CLIENTS
'''
def get_clients(request, active="True"):
    search_value = get_session(request, "s_cli_name")
    kwargs = {}
    if search_value != "":
        kwargs["name__unaccent__icontains"] = search_value
    if active == "True":
        kwargs["inactive"] = False
    if active == "False":
        kwargs["inactive"] = True
    return Client.objects.filter(**kwargs).order_by("-id")[:50]

@group_required("admins",)
def clients(request):
    return render(request, "clients/clients.html", {"items": get_clients(request)})

@group_required("admins",)
def clients_list(request):
    active = get_param(request.GET, "active")
    return render(request, "clients/clients-list.html", {"items": get_clients(request, active), "active": active})

@group_required("admins",)
def clients_search(request):
    set_session(request, "s_cli_name", get_param(request.GET, "s_cli_name"))
    return render(request, "clients/clients-list.html", {"items": get_clients(request)})

@group_required("admins",)
def clients_form(request):
    obj_id = get_param(request.GET, "obj_id")
    obj = get_or_none(Client, obj_id)
    new = False
    if obj == None:
        obj = Client.objects.create()
        url = "{}{}".format(ACCESS_PATH, obj.id)
        path = os.path.join(settings.BASE_DIR, "static", "images", "logo-asistencia-canaria.jpg")
        img_data = ContentFile(generate_qr(url, path))
        obj.qr.save('qr_{}.png'.format(obj.id), img_data, save=True)
        new = True
    return render(request, "clients/clients-form.html", {'obj': obj, 'new': new, 'emp_list': Employee.objects.all()})

@group_required("admins",)
def clients_remove(request):
    obj = get_or_none(Client, request.GET["obj_id"]) if "obj_id" in request.GET else None
    if obj != None:
        obj.qr.delete(save=True)
        obj.delete()
    return render(request, "clients/clients-list.html", {"items": get_clients(request)})

@group_required("admins",)
def clients_services(request, obj_id):
    return render(request, "clients/clients-services.html", {"obj": get_or_none(Client, obj_id)})

def client_contracts_context(obj):
    return {"obj": obj, 'service_list': ServiceType.objects.all()}

@group_required("admins",)
def clients_contracts(request, obj_id):
    return render(request, "clients/contracts/clients-contracts.html", client_contracts_context(get_or_none(Client, obj_id)))

@group_required("admins",)
def clients_contracts_form(request):
    obj = get_or_none(ClientContract, get_param(request.GET, "obj_id"))
    client = get_or_none(Client, get_param(request.GET, "client_id"))
    type_list = ServiceType.objects.all()
    context = {'obj':obj, 'client': client, 'type_list':type_list,}
    return render(request, "clients/contracts/clients-contracts-form.html", context)

def create_services(contract, service_type, num):
    ini = contract.ini
    end = contract.end
    if isinstance(ini, str):
        ini = datetime.strptime(ini, "%Y-%m-%d")
    if isinstance(end, str):
        end = datetime.strptime(end, "%Y-%m-%d")

    delta = end - ini
    step = delta / (num)
    for i in range(num):
        date = ini + i * step
        date = date.replace(hour=9, minute=0)
        #print(f'client={self.contract.client}, ini_date={date}, end_date={date}, service_type={self.service_type}')
        s = Service.objects.create(client=contract.client, contract=contract, date=date)
        st = ServiceSType.objects.create(service=s, service_type=service_type)

@group_required("admins",)
def clients_contracts_form_save(request):
    obj = get_or_none(ClientContract, get_param(request.GET, "obj_id"))
    client = get_or_none(Client, get_param(request.GET, "client_id"))
    if obj == None:
        obj = ClientContract.objects.create(client=client)
    obj.code = get_param(request.GET, "code")
    obj.ini = get_param(request.GET, "ini")
    obj.end = get_param(request.GET, "end")
    obj.porta = get_int(get_param(request.GET, "porta"))
    obj.porta_ext = get_int(get_param(request.GET, "porta_ext"))
    obj.save()
    for key in request.GET.keys():
        if key.startswith("service"):
            st_id = key.split("_")[1]
            st = get_or_none(ServiceType, st_id)
            val = get_int(get_param(request.GET, key))
            if val > 0:
                create_services(obj, st, val)
                #ccst,created = ClientContractServiceType.objects.get_or_create(contract=obj, service_type=st)
                #ccst.services = val
                #ccst.save()
                #if created:
                    #print(f'Servicio: {st.name}')
                #    ccst.create_services()

    return render(request, "clients/contracts/clients-contracts-list.html", client_contracts_context(client))

@group_required("admins",)
def clients_contracts_remove(request):
    obj = get_or_none(ClientContract, request.GET["obj_id"]) if "obj_id" in request.GET else None
    client = None
    if obj != None:
        client = obj.client
        #obj.service_types.all().delete()
        obj.services.all().delete()
        obj.delete()
    context = {"obj": client, 'service_list': ServiceType.objects.all()}
    return render(request, "clients/contracts/clients-contracts-list.html", client_contracts_context(client))

@group_required("admins",)
def clients_contracts_service_add(request):
    try:
        obj = get_or_none(ClientContract, request.GET["obj_id"])
        service = get_or_none(ServiceType, request.GET["service"])
        s = Service.objects.create(client=obj.client, contract=obj, service_type=service)
        context = {"item_list": Service.objects.filter(contract=obj, service_type=service).order_by("date")}
        return render(request, "clients/contracts/clients-contracts-services.html", context)
    except Exception as e:
        return render(request, "error_exception.html", {'exc':show_exc(e)})

@group_required("admins",)
def clients_contracts_service_remove(request):
    try:
        obj = get_or_none(Service, request.GET["obj_id"])
        contract = obj.contract
        service = obj.service_type
        obj.delete()
        context = {"item_list": Service.objects.filter(contract=contract, service_type=service).order_by("date")}
        return render(request, "clients/contracts/clients-contracts-services.html", context)
        #context = {"obj": client, 'service_list': ServiceType.objects.all()}
        #return render(request, "clients/contracts/clients-contracts-list.html", client_contracts_context(client))
    except Exception as e:
        return render(request, "error_exception.html", {'exc':show_exc(e)})

@group_required("admins",)
def clients_contracts_clone(request):
    obj = get_or_none(ClientContract, request.GET["obj_id"]) if "obj_id" in request.GET else None
    if obj != None:
        client = obj.client
        diff = obj.end - obj.ini
        #ini = obj.end + timedelta(days=1)
        ini = obj.end
        end = obj.end + diff
        #end = end.replace(day=obj.end.day)
        code = get_random_str(8)
        new_obj = ClientContract.objects.create(code=code,porta=obj.porta,porta_ext=obj.porta_ext,ini=ini,end=end,client=obj.client)
        for ccst in obj.service_types.all():
            new_ccst = ClientContractServiceType.objects.create(services=ccst.services,contract=new_obj,service_type=ccst.service_type)
            new_ccst.create_services()
    return render(request, "clients/contracts/clients-contracts-list.html", client_contracts_context(client))

@group_required("admins",)
def clients_budgets(request, obj_id):
    return render(request, "clients/budgets/clients-budgets.html", {"obj": get_or_none(Client, obj_id)})

@group_required("admins",)
def clients_budgets_form(request):
    obj = get_or_none(Budget, get_param(request.GET, "obj_id"))
    client = get_or_none(Client, get_param(request.GET, "client_id"))
    type_list = ServiceType.objects.all()
    context = {'obj':obj, 'client': client, 'type_list':type_list,}
    return render(request, "clients/budgets/clients-budgets-form.html", context)

@group_required("admins",)
def clients_budgets_form_save(request):
    obj = get_or_none(Budget, get_param(request.GET, "obj_id"))
    client = get_or_none(Client, get_param(request.GET, "client_id"))
    if obj == None:
        obj = Budget.objects.create(client=client)
    #obj.service_type = get_or_none(ServiceType, get_param(request.GET, "service_type"))
    obj.duration = get_param(request.GET, "duration")
    obj.amount = get_param(request.GET, "amount")
    obj.date = get_param(request.GET, "date")
    obj.save()

    obj.services.all().delete()
    for item in request.GET.getlist("type"):
        BudgetServiceType.objects.get_or_create(budget=obj, service_type=get_or_none(ServiceType, item))

    return render(request, "clients/budgets/clients-budgets-list.html", {"obj": client})

@group_required("admins",)
def clients_budgets_remove(request):
    obj = get_or_none(Budget, request.GET["obj_id"]) if "obj_id" in request.GET else None
    if obj != None:
        client = obj.client
        obj.delete()
    return render(request, "clients/budgets/clients-budgets-list.html", {"obj": client})

def generate_budget_pdf(request, obj):
    html_string = render_to_string("clients/budgets/clients-budgets-print.html", {"obj": obj, "date": datetime.today()})
    html = HTML(string=html_string, base_url=request.build_absolute_uri())
    pdf_bytes = html.write_pdf()
    return pdf_bytes

@group_required("admins",)
def clients_budgets_print(request, obj_id):
    obj = get_or_none(Budget, obj_id)
        
    pdf_bytes = generate_budget_pdf(request, obj)

    response = HttpResponse(pdf_bytes, content_type='application/pdf')
    response['Content-Disposition'] = 'inline; filename="presupuesto.pdf"'
    # usar attachment para descargar:
    # response['Content-Disposition'] = 'attachment; filename="presupuesto.pdf"'

    return response
    #return render(request, "clients/budgets/clients-budgets-print.html", {"obj": obj})

def clients_budgets_email(request, obj_id):
    try:
        obj = get_or_none(Budget, obj_id)
        pdf_bytes = generate_budget_pdf(request, obj)
        body = "Adjuntamos su presupuesto en formato PDF.\nGracias por contactarnos."
        send_budget_email("Presupuesto Hayek", body, obj.client.email, pdf_bytes)
        return render(request, "clients/budgets/clients-budgets-email.html", {"obj": obj})
    except Exception as e:
        return render(request, "error_exception.html", {'exc':show_exc(e)})

@group_required("admins",)
def clients_import(request):
    try:
        file_list = request.FILES.getlist('file')
        for f in file_list:
            dataReader = csv.reader(f.read().decode("utf-8").splitlines(), delimiter=",")
            i = 0
            for row in dataReader:
                if i > 0:
                    print(row)
                    name = row[1]
                    address = row[4]
                    city = row[5]
                    cp = row[6]
                    phone = row[8]
                    code = row[9]
                    email = row[66]
                    #print(nif)
                    client = Client.objects.filter(code=code).first()
                    if client == None:
                        client = Client.objects.create(code=code)
                    client.name = name
                    client.phone = phone
                    client.email = email
                    client.address = f'{address}, {cp}, {city}'
                    client.save()
                i += 1
    except Exception as e:
        print(e)
    return render(request, "clients/clients-list.html", {"items": get_clients(request)})
 
'''
    EMPLOYEE
'''
@group_required("admins",)
def employee(request, obj_id):
    idate = datetime.today().replace(day=1)
    last_day = calendar.monthrange(idate.year, idate.month)[1]
    edate = idate.replace(day=last_day)
    set_session(request, "s_employee_idate", idate.strftime("%Y-%m-%d"))
    set_session(request, "s_employee_edate", edate.strftime("%Y-%m-%d"))
    emp = get_or_none(Employee, obj_id)
    return render(request, "employee/clients.html", {"obj": emp})

@group_required("admins",)
def employee_search(request):
    obj_id = get_param(request.GET, "obj_id")
    set_session(request, "s_employee_idate", get_param(request.GET, "s_employee_idate"))
    set_session(request, "s_employee_edate", get_param(request.GET, "s_employee_edate"))
    return redirect(reverse('employee', kwargs={'obj_id': obj_id}))

@group_required("admins",)
def employee_search_client(request):
    try:
        value = get_param(request.GET, "value")
        obj = get_or_none(Employee, get_param(request.GET, "obj_id"))
        items = []
        if value != "":
            items = Client.objects.filter(name__unaccent__icontains=value)
        return render(request, "employee/client-search-list.html", {'items': items, 'obj': obj, 'value':value})
    except Exception as e:
        return render(request, "error_exception.html", {'exc':show_exc(e)})

@group_required("admins",)
def employee_form_timetable(request):
    obj = get_or_none(Employee, get_param(request.GET, "obj_id"))
    if obj != None:
        client = get_or_none(Client, get_param(request.GET, "client_id"))
        days = request.GET.getlist("day")
        ini = get_param(request.GET, "ini")
        end = get_param(request.GET, "end")
        for day in days:
            ClientTimetable.objects.create(client=client, employee=obj, day=day, ini=ini, end=end)
    return redirect(reverse('employee', kwargs={'obj_id': obj.id}))
    #return render(request, "employees/employees-form-timetable.html", {'obj': obj, 'client_list': Client.objects.all()})

@group_required("admins",)
def employee_form_timetable_remove(request, obj_id):
    obj = get_or_none(ClientTimetable, obj_id)
    emp = None
    if obj != None:
        emp = obj.employee
        obj.delete()
    return redirect(reverse('employee', kwargs={'obj_id': emp.id}))


'''
    INCIDENTS
'''
def get_incidents(request):
    i_date = datetime.strptime("{} 00:00".format(get_session(request, "s_inc_idate")), "%Y-%m-%d %H:%M")
    e_date = datetime.strptime("{} 23:59".format(get_session(request, "s_inc_edate")), "%Y-%m-%d %H:%M")
    status = get_session(request, "s_inc_status")
    emp = get_session(request, "s_inc_emp")

    kwargs = {"creation_date__range": (i_date, e_date),}
    if status != "": 
        kwargs['closed'] = True if status == "True" else False
    if emp != "": 
        user_list = [item.user for item in Employee.objects.filter(name__unaccent__icontains=emp)]
        kwargs['owner__in'] = user_list
    return Incident.objects.filter(**kwargs)

@group_required("admins",)
def incidents(request):
    init_session_date(request, "s_inc_idate")
    init_session_date(request, "s_inc_edate")
    set_session(request, "s_inc_status", "False")
    return render(request, "incidents/incidents.html", {"items": get_incidents(request)})

@group_required("admins",)
def incidents_list(request):
    item_list = get_incidents(request)
    return render(request, "incidents/incidents-list.html", {"items": item_list})

@group_required("admins",)
def incidents_search(request):
    set_session(request, "s_inc_idate", get_param(request.GET, "s_inc_idate"))
    set_session(request, "s_inc_edate", get_param(request.GET, "s_inc_edate"))
    set_session(request, "s_inc_status", get_param(request.GET, "s_inc_status"))
    set_session(request, "s_inc_emp", get_param(request.GET, "s_inc_emp"))
    item_list = get_incidents(request)
    return render(request, "incidents/incidents-list.html", {"items": item_list,})

@group_required("admins",)
def incidents_form(request):
    obj = get_or_none(Incident, get_param(request.GET, "obj_id"))
    if obj == None:
        return render(request, "error_exception.html", {'exc': 'Object not found!'})
    return render(request, "incidents/incidents-form.html", {'obj': obj,})

'''
    ITEMS
'''
def get_items(request):
    search_value = get_session(request, "s_item_name")
    kwargs = {}
    if search_value != "":
        kwargs["name__unaccent__icontains"] = search_value
        return Item.objects.filter(**kwargs)
    return Item.objects.all()

@group_required("admins",)
def items(request):
    return render(request, "items/items.html", {"items": get_items(request) })

@group_required("admins",)
def items_list(request):
    return render(request, "items/items-list.html", {"items": get_items(request)})

@group_required("admins",)
def items_search(request):
    set_session(request, "s_item_name", get_param(request.GET, "s_item_name"))
    return render(request, "items/items-list.html", {"items": get_items(request)})

@group_required("admins",)
def items_form(request):
    obj = get_or_none(Item, get_param(request.GET, "obj_id"))
    return render(request, "items/items-form.html", {'obj': obj,})

@group_required("admins",)
def items_remove(request):
    obj = get_or_none(Item, request.GET["obj_id"])
    if obj != None:
        obj.delete()
    return render(request, "items/items-list.html", {"items": Item.objects.all()})



