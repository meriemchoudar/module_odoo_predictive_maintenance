# -*- coding: utf-8 -*-
from datetime import datetime, time, timedelta

from odoo import api, fields, models
from odoo.exceptions import UserError

SEUIL_JOURS = 14


class MaintenanceEquipment(models.Model):
    _inherit = 'maintenance.equipment'

    pdm_failure_count = fields.Integer('Nombre de pannes', compute='_compute_pdm', store=True)
    pdm_threshold = fields.Integer("Seuil d'alerte (jours)", default=14)
    pdm_mtbf = fields.Float('MTBF prédictif (jours)', compute='_compute_pdm', store=True, group_operator='avg')
    pdm_next_failure = fields.Date('Prochaine panne estimée', compute='_compute_pdm', store=True)
    pdm_days_left = fields.Integer('Jours restants', compute='_compute_pdm', store=True, group_operator='avg')
    pdm_error = fields.Float('Erreur moyenne de validation (jours)', compute='_compute_pdm', store=True)
    pdm_status = fields.Selection([
        ('insufficient', 'Données insuffisantes'),
        ('ok', 'Normal'),
        ('critical', 'Critique'),
    ], string='Statut prédictif', compute='_compute_pdm', store=True)

    def _pdm_failure_dates(self):
        """Dates des pannes (demandes correctives non archivées), sans doublon."""
        self.ensure_one()
        requests = self.maintenance_ids.filtered(
            lambda r: r.maintenance_type == 'corrective'
            and not r.archive and r.request_date)
        return sorted(set(requests.mapped('request_date')))

    @staticmethod
    def _pdm_mean_gap(dates):
        gaps = [(b - a).days for a, b in zip(dates, dates[1:])]
        return sum(gaps) / len(gaps)

    @api.depends('maintenance_ids.request_date',
                 'maintenance_ids.maintenance_type',
                 'maintenance_ids.archive',
                 'pdm_threshold')
    def _compute_pdm(self):
        today = fields.Date.context_today(self)
        for equipment in self:
            dates = equipment._pdm_failure_dates()
            equipment.pdm_failure_count = len(dates)
            equipment.pdm_mtbf = 0.0
            equipment.pdm_next_failure = False
            equipment.pdm_days_left = 0
            equipment.pdm_error = 0.0
            equipment.pdm_status = 'insufficient'
            if len(dates) < 2:
                continue
            mtbf = equipment._pdm_mean_gap(dates)
            next_date = dates[-1] + timedelta(days=round(mtbf))
            equipment.pdm_mtbf = mtbf
            equipment.pdm_next_failure = next_date
            equipment.pdm_days_left = (next_date - today).days
            equipment.pdm_status = (
                'critical' if equipment.pdm_days_left <= equipment.pdm_threshold else 'ok')
            # Backtesting : prédire chaque panne avec les précédentes
            errors = []
            for i in range(2, len(dates)):
                gap = round(equipment._pdm_mean_gap(dates[:i]))
                predicted = dates[i - 1] + timedelta(days=gap)
                errors.append(abs((dates[i] - predicted).days))
            if errors:
                equipment.pdm_error = sum(errors) / len(errors)

    @api.model
    def _cron_pdm_refresh(self):
        """Actualise chaque jour les valeurs qui dépendent de la date."""
        self.search([])._compute_pdm()

    def action_pdm_plan(self):
        self.ensure_one()
        self._compute_pdm()
        if self.pdm_status == 'insufficient':
            raise UserError("Il faut au moins deux pannes à des dates différentes.")
        if self.pdm_status == 'ok':
            return self._pdm_notify("Aucune action : la machine n'est pas critique.")
        existing = self.env['maintenance.request'].search([
            ('equipment_id', '=', self.id),
            ('maintenance_type', '=', 'preventive'),
            ('archive', '=', False),
            ('stage_id.done', '=', False),
        ], limit=1)
        if existing:
            return self._pdm_notify("Une demande préventive est déjà ouverte.")
        planned = max(fields.Date.context_today(self),
                      self.pdm_next_failure - timedelta(days=3))
        values = {
            'name': "Préventif prédictif - %s" % self.name,
            'equipment_id': self.id,
            'maintenance_type': 'preventive',
            'schedule_date': datetime.combine(planned, time(9, 0)),
        }
        if self.maintenance_team_id:
            values['maintenance_team_id'] = self.maintenance_team_id.id
        self.env['maintenance.request'].create(values)
        return self._pdm_notify("Demande préventive créée.")

    def _pdm_notify(self, message):
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {'title': 'Maintenance prédictive',
                       'message': message, 'type': 'info'},
        }
