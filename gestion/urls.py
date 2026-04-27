from django.urls import path
from . import views, auto_views

urlpatterns = [ 
    path('home', views.index, name='index'),
    path('services/list', views.services_list, name='services-list'),
    path('services/search', views.services_search, name='services-search'),
    path('services/view', views.services_view, name='services-view'),
    path('services/form', views.services_form, name='services-form'),
    path('services/form-save', views.services_form_save, name='services-form-save'),
    path('services/remove', views.services_remove, name='services-remove'),
    path('services/remove-soft', views.services_remove_soft, name='services-remove-soft'),
    path('services/print/<int:obj_id>', views.services_print, name='services-print'),
    path('services/email/<int:obj_id>', views.services_email, name='services-email'),

    #---------------------- EMPLOYEES -----------------------
    path('employees', views.employees, name='employees'),
    path('employees/list', views.employees_list, name='employees-list'),
    path('employees/search', views.employees_search, name='employees-search'),
    path('employees/form', views.employees_form, name='employees-form'),
    path('employees/remove', views.employees_remove, name='employees-remove'),
    path('employees/save-email', views.employees_save_email, name='employees-save-email'),

    path('employees/cars/<int:obj_id>', views.employees_cars, name='employees-cars'),
    path('employees/cars/list', views.employees_cars_list, name='employees-cars-list'),
    path('employees/cars/form', views.employees_cars_form, name='employees-cars-form'),
    path('employees/cars/remove', views.employees_cars_remove, name='employees-cars-remove'),
    path('employees/cars/gas/form', views.employees_cars_gas_form, name='employees-cars-gas-form'),
    path('employees/cars/gas/remove', views.employees_cars_gas_remove, name='employees-cars-gas-remove'),

    #---------------------- EMPLOYEE -----------------------
    path('employee/<int:obj_id>', views.employee, name='employee'),
    path('employee/search', views.employee_search, name='employee-search'),
    path('employee/search-client', views.employee_search_client, name='employee-search-client'),
    path('employee/form/timetable', views.employee_form_timetable, name='employee-form-timetable'),
    path('employee/form/timetable/remove/<int:obj_id>', views.employee_form_timetable_remove, name='employee-form-timetable-remove'),

    #------------------------- CLIENTS -----------------------
    path('clients', views.clients, name='clients'),
    path('clients/list', views.clients_list, name='clients-list'),
    path('clients/search', views.clients_search, name='clients-search'),
    path('clients/form', views.clients_form, name='clients-form'),
    path('clients/remove', views.clients_remove, name='clients-remove'),
    path('clients/services/<int:obj_id>', views.clients_services, name='clients-services'),
    path('clients/import', views.clients_import, name='clients-import'),

    path('clients/contracts/<int:obj_id>', views.clients_contracts, name='clients-contracts'),
    path('clients/contracts/form', views.clients_contracts_form, name='clients-contracts-form'),
    path('clients/contracts/form-save', views.clients_contracts_form_save, name='clients-contracts-form-save'),
    path('clients/contracts/remove', views.clients_contracts_remove, name='clients-contracts-remove'),
    path('clients/contracts/service-add', views.clients_contracts_service_add, name='clients-contracts-service-add'),
    path('clients/contracts/service-remove', views.clients_contracts_service_remove, name='clients-contracts-service-remove'),
    path('clients/contracts/clone', views.clients_contracts_clone, name='clients-contracts-clone'),

    path('clients/budgets/<int:obj_id>', views.clients_budgets, name='clients-budgets'),
    path('clients/budgets/form', views.clients_budgets_form, name='clients-budgets-form'),
    path('clients/budgets/form-save', views.clients_budgets_form_save, name='clients-budgets-form-save'),
    path('clients/budgets/remove', views.clients_budgets_remove, name='clients-budgets-remove'),
    path('clients/budgets/print/<int:obj_id>', views.clients_budgets_print, name='clients-budgets-print'),
    path('clients/budgets/email/<int:obj_id>', views.clients_budgets_email, name='clients-budgets-email'),

    #---------------------- INCIDENTS -----------------------
    path('incidents', views.incidents, name='incidents'),
    path('incidents/list', views.incidents_list, name='incidents-list'),
    path('incidents/search', views.incidents_search, name='incidents-search'),
    path('incidents/form', views.incidents_form, name='incidents-form'),

    #---------------------- ITEMS -----------------------
    path('items', views.items, name='items'),
    path('items/list', views.items_list, name='items-list'),
    path('items/search', views.items_search, name='items-search'),
    path('items/form', views.items_form, name='items-form'),
    path('items/remove', views.items_remove, name='items-remove'),

    #---------------------- AUTO -----------------------
    path('autosave_field/', auto_views.autosave_field, name='autosave_field'),
    path('autosave_fields/', auto_views.autosave_fields, name='autosave_fields'),
    path('autoremove_obj/', auto_views.autoremove_obj, name='autoremove_obj'),
]

