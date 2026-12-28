# -*- coding: utf-8 -*-
{
    'name': 'Maintenance Prédictive',
    'version': '17.0.1.1.0',
    'summary': 'Prédiction de la prochaine panne et planification préventive',
    'category': 'Manufacturing/Maintenance',
    'depends': ['maintenance'],
    'data': [
        'security/ir.model.access.csv',
        'views/equipment_views.xml',
        'views/equipment_graph_views.xml',
        'data/ir_cron.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
