from django.urls import path
from pwa import views


urlpatterns = [
    path('', views.index, name="pwa-home"),
    path('home/', views.index, name="pwa-home"),
    path('login/', views.pin_login, name="pwa-login"),
    path('logoff/', views.pin_logout, name="pwa-logout"),

    # EMPLOYEES
    path('employee/', views.employee_home, name="pwa-employee"),
    path('employee/service/list/', views.employee_service_list, name="pwa-employee-service-list"),
    path('employee/service/', views.employee_service, name="pwa-employee-service"),
    path('employee/service/save/', views.employee_service_save, name="pwa-employee-service-save"),
    #path('employee/service/<int:obj_id>/', views.employee_service, name="pwa-employee-service"),

    path('employee/service/step1/', views.employee_service_step1, name="pwa-employee-service-step1"),
    path('employee/service/step11/', views.employee_service_step11, name="pwa-employee-service-step11"),
    path('employee/service/step2/', views.employee_service_step2, name="pwa-employee-service-step2"),
    path('employee/service/step3/', views.employee_service_step3, name="pwa-employee-service-step3"),
    path('employee/service/step4/', views.employee_service_step4, name="pwa-employee-service-step4"),
    path('employee/service/step5/', views.employee_service_step5, name="pwa-employee-service-step5"),
    path('employee/service/step6/', views.employee_service_step6, name="pwa-employee-service-step6"),

    #path('employee/service/new/<int:obj_id>/', views.employee_service_new, name="pwa-employee-service-new"),
    #path('employee/service/new/save/', views.employee_service_new_save, name="pwa-employee-service-new-save"),
    #path('employee/service/save/', views.employee_service_save, name="pwa-employee-service-save"),

    path('employee/notes/', views.employee_notes, name="pwa-employee-notes"),
    path('employee/note/', views.employee_note, name="pwa-employee-note"),
    path('employee/note/save/', views.employee_note_save, name="pwa-employee-note-save"),

    # BUDGETS
    path('employee/budget/list/', views.employee_budget_list, name="pwa-employee-budget-list"),
    path('employee/budget/step1/', views.employee_budget_step1, name="pwa-employee-budget-step1"),
    path('employee/budget/step11/', views.employee_budget_step11, name="pwa-employee-budget-step11"),
    path('employee/budget/step12/', views.employee_budget_step12, name="pwa-employee-budget-step12"),
    path('employee/budget/step2/', views.employee_budget_step2, name="pwa-employee-budget-step2"),
    path('employee/budget/step3/', views.employee_budget_step3, name="pwa-employee-budget-step3"),

    # INCIDENTS
    path('incidents/incidents', views.incidents, name="pwa-incidents"),
    path('incidents/incidents/add', views.incidents_add, name="pwa-incidents-add"),
    path('incidents/incidents/save', views.incidents_save, name="pwa-incidents-save"),
]

