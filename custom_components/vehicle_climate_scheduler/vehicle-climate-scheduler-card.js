const D="vehicle_climate_scheduler";
const VERSION="0.1.17";
// BEGIN GENERATED VCS MESSAGES
const VCS_MESSAGES={
  "da": {
    "activities": "Aktiviteter",
    "activity_created": "Aktiviteten er oprettet.",
    "activity_deleted": "Aktiviteten er slettet.",
    "activity_disabled": "Aktiviteten er deaktiveret.",
    "activity_enabled": "Aktiviteten er aktiveret.",
    "adapter_preview_active": "Adaptertest aktiv",
    "adapter_preview_active_no_commands_sent": "Adaptertest aktiv – ingen kommandoer sendes",
    "adapter_preview_failed": "Adaptertest mislykkedes",
    "adapter_preview_passed_no_command_sent": "Adaptertest godkendt – ingen kommando sendt",
    "add_new_activity": "+ Ny aktivitet",
    "add_return": "Tilføj returrejse",
    "all_days": "Alle dage",
    "allowed_prefix": "Tilladt: ",
    "already_off": "Allerede slået fra",
    "attempt_saved_result_unknown": "Forsøg gemt – resultat ukendt",
    "automatic_resource_registration_requires_attention_in_ha_status_prefix": "Automatisk ressourceregistrering kræver opmærksomhed i HA. Status: ",
    "automatic_stop_relinquished_check_vehicle": "Automatisk stop opgivet – kontrollér bilen",
    "both_departures": "Begge afgange",
    "both_departures_share_the_same_settings_holiday_rules_follow_the_outbound_date": "Begge afgange bruger de samme indstillinger. Helligdagsregler følger udrejsens dato.",
    "both_outbound_and_return_departures_will_be_deleted": "Både ud- og returrejsens afgang slettes.",
    "cancel": "Annuller",
    "cancel_both_departures": "Aflys begge afgange",
    "cancel_outbound": "Aflys udrejsen",
    "cancel_return": "Aflys returrejsen",
    "cancel_this_occurrence": "Aflys denne forekomst",
    "cancelled": "Aflyst",
    "change_operating_mode_in_settings_devices_services_vehicle_climate_scheduler": "Skift driftstilstand under Indstillinger → Enheder og tjenester → Vehicle Climate Scheduler.",
    "changes_affect_scheduling_these_actions_do_not_stop_an_ongoing_climate_session": "Ændringerne påvirker planlægningen. Handlingerne stopper ikke en igangværende klimatisering.",
    "changes_saved": "Ændringerne er gemt.",
    "check_date_time_temperature_and_duration_before_duplicating": "Kontrollér dato, tid, temperatur og varighed før duplikeringshandlingen.",
    "checked_holiday_rule_applies_unchecked_ordinary_day": "Markeret = helligdagsreglen gælder. Ikke markeret = almindelig dag.",
    "choices_apply_permanently_including_future_years_year_only_changes_displayed_dates": "Valgene gælder permanent, også kommende år. Året ændrer kun de viste datoer.",
    "choose_a_return_time_after_outbound_or_select_next_day": "Vælg et returtidspunkt efter udrejsen, eller vælg næste dag.",
    "choose_valid_date_time_duration_and_weekdays": "Vælg gyldig dato, tid, varighed og ugedage.",
    "climate_action_returned_vehicle_unconfirmed": "Klimahandling returneret – bilens status ubekræftet",
    "climate_continuity_changed_manual_control_retained": "Klimasessionens kontinuitet ændret; manuel styring bevares",
    "climate_reported_active": "Klimatisering rapporteret aktiv",
    "climate_reported_off": "Klimatisering rapporteret slået fra",
    "climate_start_is_too_soon": "Klimastart ligger for tæt på nu.",
    "climate_start_must_be_at_least_60_seconds_in_the_future": "Klimastart skal ligge mindst 60 sekunder frem i tiden.",
    "climate_start_prefix": "Klimastart: ",
    "close": "Luk",
    "completed_simulated": "Afsluttet (simuleret)",
    "copy": " (kopi)",
    "could_not_undo_cancellation_prefix": "Kunne ikke fortryde aflysningen: ",
    "delete_activity": "Slet aktivitet?",
    "delete_activity_2": "Slet aktivitet",
    "delete_both_departures": "Slet begge afgange",
    "delete_entire_series": "Slet hele serien",
    "deletion_cannot_be_undone_history_is_retained_and_deletion_does_not_stop_an_ongoing_climate_session": "Sletning kan ikke fortrydes. Historikken bevares, og sletningen stopper ikke en igangværende klimatisering.",
    "departure": "Afgang",
    "departure_is_in_the_past": "Afgangen er passeret.",
    "departure_prefix": "Afgang: ",
    "departures": "Afgange",
    "difference_prefix": "Forskel: ",
    "disable_both_departures": "Deaktiver begge afgange",
    "disable_departure": "Deaktiver afgangen",
    "disable_series": "Deaktiver serien",
    "disabled": "Deaktiveret",
    "disabled_2": " · Deaktiveret",
    "dismiss_message": "Luk meddelelse",
    "duplicate_activity": "Dupliker aktivitet",
    "duration_is_not_allowed_in_this_operating_mode": "Varigheden er ikke tilladt i denne driftstilstand.",
    "each_departure_can_be_changed_before_its_scheduled_climate_start_the_date_refers_to_the_outbound_trip_even_for_next_day_returns": "Hver afgang kan ændres inden sin planlagte klimastart. Datoen gælder udrejsen, også ved returrejse næste dag.",
    "edit": "Rediger",
    "edit_activity": "Rediger aktivitet",
    "edit_activity_prefix": "Rediger aktivitet: ",
    "enable_both_departures": "Aktivér begge afgange",
    "enable_departure": "Aktivér afgangen",
    "enable_series": "Aktivér serien",
    "enabled": "Aktiveret",
    "end_date_cannot_precede_start_date": "Slutdato må ikke ligge før startdato.",
    "end_date_optional_inclusive": "Slutdato (valgfri, inklusive)",
    "end_pause": "Afslut pause",
    "error": "Fejl",
    "external_weather_lookup_not_authorized_for_this_vehicle": "Eksterne vejropslag er ikke godkendt for denne bil",
    "first_departure_prefix": "Første afgang: ",
    "first_departure_return_prefix": "Første afgang (retur): ",
    "fixed_temperature_source": "Fast temperaturkilde",
    "forecast_not_measured_cabin_temperature": "Prognose, ikke målt kabinetemperatur",
    "forecast_outdoor_temperature_prefix": "Forventet udetemperatur: ",
    "frontend_and_integration_versions_differ_refresh_the_browser_frontend_prefix": "Frontend og integration har forskellige versioner. Opdater browseren. Frontend: ",
    "gps_position_unavailable": "GPS-position utilgængelig",
    "ha_action_returned_vehicle_unconfirmed": "HA-handling returneret – bilens status ubekræftet",
    "ha_reports_active_climate_mode_physical_verification_required": "HA rapporterer aktiv klimatisering – fysisk kontrol kræves",
    "ha_zone_temperature_source": "Temperaturkilde for HA-zone",
    "hide_inactive_departures": "Skjul inaktive afgange",
    "history": "Historik",
    "holiday": "Helligdag",
    "holiday_ascension_day": "Kristi himmelfartsdag",
    "holiday_boxing_day": "Anden juledag",
    "holiday_christmas_day": "Juledag",
    "holiday_constitution_day": "Norges grundlovsdag",
    "holiday_easter_monday": "Anden påskedag",
    "holiday_easter_sunday": "Påskedag",
    "holiday_good_friday": "Langfredag",
    "holiday_labour_day": "1. maj",
    "holiday_maundy_thursday": "Skærtorsdag",
    "holiday_new_years_day": "Nytårsdag",
    "holiday_rule_saved": "Helligdagsreglen er gemt.",
    "holiday_whit_monday": "Anden pinsedag",
    "holiday_whit_sunday": "Pinsedag",
    "holidays": "Helligdage",
    "integration_prefix": "Integration: ",
    "invalid_gps_position": "Ugyldig GPS-position",
    "invalid_temperature_mode": "Ugyldig temperaturtilstand",
    "invalid_temperature_or_unit": "Ugyldig temperatur eller enhed",
    "invalid_temperature_policy": "Ugyldig temperaturregel",
    "invalid_temperature_source": "Ugyldig temperaturkilde",
    "invalid_zone_mapping": "Ugyldig zonetilknytning",
    "loading": "Indlæser…",
    "location_report_is_stale": "Positionsdata er for gamle",
    "manage_activities": "Administrer aktiviteter",
    "manage_activity": "Administrer aktivitet",
    "manage_activity_prefix": "Administrer aktivitet: ",
    "manage_departure_prefix": "Administrer afgang: ",
    "met_forecast_at_vehicle_location": "MET – prognose ved bilens position",
    "minutes_before_departure": "Minutter før afgang",
    "minutes_remaining": "minutter tilbage",
    "multiple_mapped_zones_overlap": "Flere tilknyttede zoner overlapper",
    "name_optional": "Navn (valgfrit)",
    "new_activity": "Ny aktivitet",
    "next_day": " næste dag",
    "next_day_2": "Næste dag",
    "no_climate_events_recorded": "Ingen klimahændelser registreret",
    "no_eligible_future_occurrences": "Ingen gyldige fremtidige forekomster.",
    "no_further_scheduled_starts": "Ingen flere planlagte starter",
    "no_planned_departures": "Ingen planlagte afgange",
    "no_scheduled_departures": "Ingen planlagte afgange",
    "no_temperature_restriction_calendar_controls": "Ingen temperaturbegrænsning – kalenderen styrer",
    "no_temperature_source_mapped_to_vehicle_zone": "Ingen temperaturkilde knyttet til bilens zone",
    "no_valid_forecast_at_climate_start": "Ingen gyldig prognose ved klimastart",
    "no_valid_occurrence_on_this_date_or_scheduled_climate_start_has_passed": "Ingen gyldig forekomst på datoen, eller planlagt klimastart er passeret.",
    "occurrence_cancelled": "Forekomsten {date} er aflyst.",
    "occurrence_cannot_be_changed_after_scheduled_climate_start": "Forekomsten kan ikke ændres efter planlagt klimastart.",
    "occurrence_date": "Dato for forekomst",
    "occurrence_restored": "Aflysningen for {date} er ophævet.",
    "once": "Én gang",
    "other_vehicle_profiles_are_unaffected": "Andre bilprofiler påvirkes ikke.",
    "outbound": "Udrejse",
    "outbound_date": "Dato for udrejsen",
    "overrides_the_temperature_policy_only_never_safety_restrictions": "Tilsidesætter kun temperaturreglen, aldrig sikkerhedsbegrænsningerne.",
    "pause_ended": "Pausen er afsluttet.",
    "pause_series": "Sæt serien på pause",
    "pause_series_through": "Sæt serien på pause til og med",
    "pause_through_prefix": "Pause til og med ",
    "paused": "På pause",
    "paused_through_prefix": "På pause til og med ",
    "pending": "Afventer",
    "physical_adapter_unsupported": "Fysisk adapter understøttes ikke",
    "physical_scheduling_blocked_or_unconfirmed": "Fysisk kalenderstyring blokeret eller ubekræftet",
    "physical_scheduling_inhibited_native_safety_control": "Fysisk kalenderstyring spærret – indbygget sikkerhedsspærre",
    "physical_scheduling_ready": "Fysisk kalenderstyring klar",
    "physical_scheduling_sends_real_commands_when_enabled_in_vehicle_settings_simulation_and_adapter_preview_send_no_commands": "Fysisk kalenderstyring sender virkelige kommandoer, når den er aktiveret i Bilindstillinger. Simulering og adaptertest sender ingen kommandoer.",
    "planned_departure": "Planlagt afgang",
    "planned_start_prefix": "Planlagt start: ",
    "precondition_regardless_of_temperature_policy": "Klimatiser uanset temperaturreglen",
    "preconditioning_duration_must_be_within_the_allowed_range": "Klimatiseringens varighed skal ligge inden for det tilladte interval.",
    "recorded_prefix": "Registreret: ",
    "refresh": "Opdater",
    "removing_the_return_leaves_the_cancelled_outbound_disabled_enable_it_separately_if_needed": "Hvis returrejsen fjernes, forbliver den aflyste udrejse deaktiveret. Aktivér den separat efter behov.",
    "repeat_weekly": "Gentag ugentligt",
    "reported_climate_mode_prefix": "Rapporteret klimatiseringstilstand: ",
    "reported_outdoor_temperature_prefix": "Rapporteret udetemperatur: ",
    "restart_check_vehicle_manually": "Genstart – kontrollér bilen manuelt",
    "restore_both_departures": "Genaktivér begge afgange",
    "restore_outbound": "Genaktivér udrejsen",
    "restore_return": "Genaktivér returrejsen",
    "return": "Returrejse",
    "return_day": "Returdag",
    "return_departure": "Afgang for returrejsen",
    "return_must_be_after_the_outbound_departure": "Returrejsen skal afgå efter udrejsen.",
    "return_prefix": "Retur: ",
    "return_time_is_not_valid_on_the_selected_date": "Returtidspunktet er ikke gyldigt på den valgte dato.",
    "returned": "Returneret",
    "round_trip": "Tur og retur",
    "safety_guard_or_authorization_changed_manual_control_retained": "Sikkerhedsspærre eller tilladelse ændret; manuel styring bevares",
    "same_day": "Samme dag",
    "save": "Gem",
    "scheduled_departures_check_dispatch_mode_in_settings_devices_services_vehicle_climate_scheduler": "Planlagte afgange · Kontrollér driftstilstand under Indstillinger → Enheder og tjenester → Vehicle Climate Scheduler",
    "select_a_date_in_the_series_vcs_validates_the_date_and_climate_start_when_saving": "Vælg en dato i serien. VCS validerer dato og klimastart ved lagring.",
    "select_a_start_date": "Vælg startdato.",
    "select_at_least_one_weekday": "Vælg mindst én ugedag.",
    "select_departure_time": "Vælg afgangstidspunkt.",
    "selected_holidays": "Valgte helligdage",
    "series_paused_through": "Serien er sat på pause til og med {date}.",
    "settings_are_hidden_until_the_connection_is_restored": "Indstillinger er skjult, indtil forbindelsen er genoprettet.",
    "show_dates_for": "Vis datoer for",
    "show_fewer_departures": "Vis færre afgange",
    "show_inactive_departures": "Vis inaktive afgange",
    "show_more_departures": "Vis flere afgange",
    "simulated_climate_running": "Simuleret klimatisering i gang",
    "simulated_start": "Simuleret start",
    "simulation_off": "Simulering fra",
    "skip_holidays": "Udelad helligdage",
    "skipped_before_arming": "Udeladt – før aktivering",
    "skipped_departure_expired": "Udeladt – afgangen er passeret",
    "skipped_duration_outside_10_30_minutes": "Udeladt – varighed uden for 10–30 minutter",
    "skipped_overlapping_activity": "Udeladt – overlappende aktivitet",
    "skipped_safety_condition_or_duration": "Udeladt – sikkerhedsbetingelse eller varighed",
    "skipped_safety_guard": "Udeladt – sikkerhedsspærre",
    "skipped_start_window_missed": "Udeladt – startvindue er passeret",
    "skipped_temperature_policy": "Udeladt – temperaturregel",
    "start_confirmed_prefix": "Start bekræftet: ",
    "start_date": "Startdato",
    "start_recorded_awaiting_confirmation": "Start registreret – afventer bekræftelse",
    "start_returned_but_session_continuity_not_confirmed_manual_check_required": "Start returneret, men sessionens kontinuitet er ikke bekræftet; manuel kontrol kræves",
    "step_prefix": "trin ",
    "stop_attempt_recorded": "Stopforsøg registreret",
    "stop_confirmed_prefix": "Stop bekræftet: ",
    "stop_requested_prefix": "Stopkommando: ",
    "stop_window_missed_manual_control_retained": "Stopvinduet er passeret; manuel styring bevares",
    "suggest_earliest_departure": "Foreslå tidligste afgang",
    "target_prefix": "Mål: ",
    "temperature_basis_prefix": "Temperaturgrundlag: ",
    "temperature_c": "Temperatur °C",
    "temperature_difference_exceeds_tolerance": "Temperaturforskellen overstiger tolerancen",
    "temperature_must_be_prefix": "Temperaturen skal være ",
    "temperature_policy_overridden": "Temperaturreglen tilsidesat",
    "temperature_report_is_stale": "Temperaturdata er for gamle",
    "temperature_source_unavailable": "Temperaturkilde utilgængelig",
    "temperature_source_unavailable_2": "Temperaturkilden er utilgængelig",
    "the_activity_remains_disabled": "Aktiviteten forbliver deaktiveret.",
    "the_entire_series_and_all_planned_occurrences_will_be_deleted": "Hele serien og alle planlagte forekomster slettes.",
    "the_planned_departure_will_be_deleted": "Den planlagte afgang slettes.",
    "this_date_is_cancelled": "Denne dato er aflyst.",
    "timeout": "Timeout",
    "tolerance_prefix": "Tolerance: ",
    "uncertain_result_no_retry": "Usikkert resultat – intet nyt forsøg",
    "uncertain_stop_no_retry": "Usikkert stop – intet nyt forsøg",
    "undo": "Fortryd",
    "undo_cancellation": "Fortryd aflysning",
    "unknown": "ukendt",
    "vehicle_location_unavailable": "Bilens position er utilgængelig",
    "vehicle_tracker_cannot_be_uniquely_identified": "Bilens sporingsenhed kan ikke identificeres entydigt",
    "waiting_for_climate_start": "Afventer klimastart",
    "waiting_for_integration_retrying_automatically": "Afventer integrationen. Forsøger automatisk igen…",
    "weather_cache_capacity_reached": "Vejrcachen har nået kapacitetsgrænsen",
    "weather_forecast_is_stale": "Vejrprognosen er for gammel",
    "weekday_1": "Man",
    "weekday_2": "Tir",
    "weekday_3": "Ons",
    "weekday_4": "Tor",
    "weekday_5": "Fre",
    "weekday_6": "Lør",
    "weekday_7": "Søn",
    "weekly": "Ugentligt",
    "within_temperature_tolerance": "Inden for temperaturtolerancen"
  },
  "de": {
    "activities": "Aktivitäten",
    "activity_created": "Aktivität erstellt.",
    "activity_deleted": "Aktivität gelöscht.",
    "activity_disabled": "Aktivität deaktiviert.",
    "activity_enabled": "Aktivität aktiviert.",
    "adapter_preview_active": "Adaptertest aktiv",
    "adapter_preview_active_no_commands_sent": "Adaptertest aktiv – keine Befehle gesendet",
    "adapter_preview_failed": "Adaptertest fehlgeschlagen",
    "adapter_preview_passed_no_command_sent": "Adaptertest erfolgreich – kein Befehl gesendet",
    "add_new_activity": "+ Neue Aktivität",
    "add_return": "Rückfahrt hinzufügen",
    "all_days": "Alle Tage",
    "allowed_prefix": "Zulässig: ",
    "already_off": "Bereits ausgeschaltet",
    "attempt_saved_result_unknown": "Versuch gespeichert – Ergebnis unbekannt",
    "automatic_resource_registration_requires_attention_in_ha_status_prefix": "Automatische Ressourcenregistrierung in HA prüfen. Status: ",
    "automatic_stop_relinquished_check_vehicle": "Automatischer Stopp aufgegeben – Fahrzeug prüfen",
    "both_departures": "Beide Abfahrten",
    "both_departures_share_the_same_settings_holiday_rules_follow_the_outbound_date": "Beide Abfahrten verwenden dieselben Einstellungen. Feiertagsregeln richten sich nach dem Datum der Hinfahrt.",
    "both_outbound_and_return_departures_will_be_deleted": "Hin- und Rückfahrt werden gelöscht.",
    "cancel": "Abbrechen",
    "cancel_both_departures": "Beide Abfahrten absagen",
    "cancel_outbound": "Hinfahrt absagen",
    "cancel_return": "Rückfahrt absagen",
    "cancel_this_occurrence": "Diesen Termin absagen",
    "cancelled": "Abgesagt",
    "change_operating_mode_in_settings_devices_services_vehicle_climate_scheduler": "Betriebsmodus unter Einstellungen → Geräte & Dienste → Vehicle Climate Scheduler ändern.",
    "changes_affect_scheduling_these_actions_do_not_stop_an_ongoing_climate_session": "Die Änderungen betreffen die Planung. Diese Aktionen beenden keine laufende Klimatisierung.",
    "changes_saved": "Änderungen gespeichert.",
    "check_date_time_temperature_and_duration_before_duplicating": "Datum, Uhrzeit, Temperatur und Dauer vor dem Duplizieren prüfen.",
    "checked_holiday_rule_applies_unchecked_ordinary_day": "Markiert = Feiertagsregel gilt. Nicht markiert = gewöhnlicher Tag.",
    "choices_apply_permanently_including_future_years_year_only_changes_displayed_dates": "Die Auswahl gilt dauerhaft, auch in Folgejahren. Das Jahr ändert nur die angezeigten Daten.",
    "choose_a_return_time_after_outbound_or_select_next_day": "Rückfahrzeit nach der Hinfahrt wählen oder den nächsten Tag auswählen.",
    "choose_valid_date_time_duration_and_weekdays": "Gültiges Datum, Uhrzeit, Dauer und Wochentage auswählen.",
    "climate_action_returned_vehicle_unconfirmed": "Klimatisierungsaktion zurückgekehrt – Fahrzeugstatus unbestätigt",
    "climate_continuity_changed_manual_control_retained": "Kontinuität der Klimatisierung geändert; manuelle Kontrolle bleibt erforderlich",
    "climate_reported_active": "Klimatisierung als aktiv gemeldet",
    "climate_reported_off": "Klimatisierung als ausgeschaltet gemeldet",
    "climate_start_is_too_soon": "Klimatisierungsbeginn liegt zu nahe.",
    "climate_start_must_be_at_least_60_seconds_in_the_future": "Klimatisierungsbeginn muss mindestens 60 Sekunden in der Zukunft liegen.",
    "climate_start_prefix": "Klimatisierungsbeginn: ",
    "close": "Schließen",
    "completed_simulated": "Abgeschlossen (simuliert)",
    "copy": " (Kopie)",
    "could_not_undo_cancellation_prefix": "Absage konnte nicht rückgängig gemacht werden: ",
    "delete_activity": "Aktivität löschen?",
    "delete_activity_2": "Aktivität löschen",
    "delete_both_departures": "Beide Abfahrten löschen",
    "delete_entire_series": "Gesamte Serie löschen",
    "deletion_cannot_be_undone_history_is_retained_and_deletion_does_not_stop_an_ongoing_climate_session": "Das Löschen kann nicht rückgängig gemacht werden. Der Verlauf bleibt erhalten; eine laufende Klimatisierung wird dadurch nicht beendet.",
    "departure": "Abfahrt",
    "departure_is_in_the_past": "Die Abfahrt liegt in der Vergangenheit.",
    "departure_prefix": "Abfahrt: ",
    "departures": "Abfahrten",
    "difference_prefix": "Differenz: ",
    "disable_both_departures": "Beide Abfahrten deaktivieren",
    "disable_departure": "Abfahrt deaktivieren",
    "disable_series": "Serie deaktivieren",
    "disabled": "Deaktiviert",
    "disabled_2": " · Deaktiviert",
    "dismiss_message": "Meldung schließen",
    "duplicate_activity": "Aktivität duplizieren",
    "duration_is_not_allowed_in_this_operating_mode": "Dauer in diesem Betriebsmodus nicht zulässig.",
    "each_departure_can_be_changed_before_its_scheduled_climate_start_the_date_refers_to_the_outbound_trip_even_for_next_day_returns": "Jede Abfahrt kann vor ihrem geplanten Klimatisierungsbeginn geändert werden. Das Datum bezieht sich auf die Hinfahrt, auch bei Rückfahrt am Folgetag.",
    "edit": "Bearbeiten",
    "edit_activity": "Aktivität bearbeiten",
    "edit_activity_prefix": "Aktivität bearbeiten: ",
    "enable_both_departures": "Beide Abfahrten aktivieren",
    "enable_departure": "Abfahrt aktivieren",
    "enable_series": "Serie aktivieren",
    "enabled": "Aktiviert",
    "end_date_cannot_precede_start_date": "Das Enddatum darf nicht vor dem Startdatum liegen.",
    "end_date_optional_inclusive": "Enddatum (optional, einschließlich)",
    "end_pause": "Pause beenden",
    "error": "Fehler",
    "external_weather_lookup_not_authorized_for_this_vehicle": "Externe Wetterabfragen sind für dieses Fahrzeug nicht genehmigt",
    "first_departure_prefix": "Erste Abfahrt: ",
    "first_departure_return_prefix": "Erste Abfahrt (Rückfahrt): ",
    "fixed_temperature_source": "Feste Temperaturquelle",
    "forecast_not_measured_cabin_temperature": "Prognose, keine gemessene Innenraumtemperatur",
    "forecast_outdoor_temperature_prefix": "Prognostizierte Außentemperatur: ",
    "frontend_and_integration_versions_differ_refresh_the_browser_frontend_prefix": "Frontend und Integration haben unterschiedliche Versionen. Browser aktualisieren. Frontend: ",
    "gps_position_unavailable": "GPS-Position nicht verfügbar",
    "ha_action_returned_vehicle_unconfirmed": "HA-Aktion zurückgekehrt – Fahrzeugstatus unbestätigt",
    "ha_reports_active_climate_mode_physical_verification_required": "HA meldet aktiven Klimamodus – physische Kontrolle erforderlich",
    "ha_zone_temperature_source": "Temperaturquelle der HA-Zone",
    "hide_inactive_departures": "Inaktive Abfahrten ausblenden",
    "history": "Verlauf",
    "holiday": "Feiertag",
    "holiday_ascension_day": "Christi Himmelfahrt",
    "holiday_boxing_day": "Zweiter Weihnachtstag",
    "holiday_christmas_day": "Erster Weihnachtstag",
    "holiday_constitution_day": "Norwegischer Verfassungstag",
    "holiday_easter_monday": "Ostermontag",
    "holiday_easter_sunday": "Ostersonntag",
    "holiday_good_friday": "Karfreitag",
    "holiday_labour_day": "Tag der Arbeit",
    "holiday_maundy_thursday": "Gründonnerstag",
    "holiday_new_years_day": "Neujahrstag",
    "holiday_rule_saved": "Feiertagsregel gespeichert.",
    "holiday_whit_monday": "Pfingstmontag",
    "holiday_whit_sunday": "Pfingstsonntag",
    "holidays": "Feiertage",
    "integration_prefix": "Integration: ",
    "invalid_gps_position": "Ungültige GPS-Position",
    "invalid_temperature_mode": "Ungültiger Temperaturmodus",
    "invalid_temperature_or_unit": "Ungültige Temperatur oder Einheit",
    "invalid_temperature_policy": "Ungültige Temperaturregel",
    "invalid_temperature_source": "Ungültige Temperaturquelle",
    "invalid_zone_mapping": "Ungültige Zonenzuordnung",
    "loading": "Wird geladen…",
    "location_report_is_stale": "Positionsdaten veraltet",
    "manage_activities": "Aktivitäten verwalten",
    "manage_activity": "Aktivität verwalten",
    "manage_activity_prefix": "Aktivität verwalten: ",
    "manage_departure_prefix": "Abfahrt verwalten: ",
    "met_forecast_at_vehicle_location": "MET – Prognose am Fahrzeugstandort",
    "minutes_before_departure": "Minuten vor Abfahrt",
    "minutes_remaining": "Minuten verbleibend",
    "multiple_mapped_zones_overlap": "Mehrere zugeordnete Zonen überlappen sich",
    "name_optional": "Name (optional)",
    "new_activity": "Neue Aktivität",
    "next_day": " am Folgetag",
    "next_day_2": "Folgetag",
    "no_climate_events_recorded": "Keine Klimatisierungsereignisse erfasst",
    "no_eligible_future_occurrences": "Keine gültigen zukünftigen Termine.",
    "no_further_scheduled_starts": "Keine weiteren geplanten Starts",
    "no_planned_departures": "Keine geplanten Abfahrten",
    "no_scheduled_departures": "Keine geplanten Abfahrten",
    "no_temperature_restriction_calendar_controls": "Keine Temperaturbeschränkung – Kalender steuert",
    "no_temperature_source_mapped_to_vehicle_zone": "Keine Temperaturquelle der Fahrzeugzone zugeordnet",
    "no_valid_forecast_at_climate_start": "Keine gültige Prognose zum Klimatisierungsbeginn",
    "no_valid_occurrence_on_this_date_or_scheduled_climate_start_has_passed": "Kein gültiger Termin an diesem Datum oder geplanter Klimatisierungsbeginn bereits verstrichen.",
    "occurrence_cancelled": "Termin am {date} abgesagt.",
    "occurrence_cannot_be_changed_after_scheduled_climate_start": "Termin kann nach dem geplanten Klimatisierungsbeginn nicht geändert werden.",
    "occurrence_date": "Termindatum",
    "occurrence_restored": "Absage für den {date} aufgehoben.",
    "once": "Einmalig",
    "other_vehicle_profiles_are_unaffected": "Andere Fahrzeugprofile bleiben unverändert.",
    "outbound": "Hinfahrt",
    "outbound_date": "Datum der Hinfahrt",
    "overrides_the_temperature_policy_only_never_safety_restrictions": "Setzt nur die Temperaturregel außer Kraft, niemals Sicherheitsbeschränkungen.",
    "pause_ended": "Pause beendet.",
    "pause_series": "Serie pausieren",
    "pause_series_through": "Serie pausieren bis einschließlich",
    "pause_through_prefix": "Pause bis einschließlich ",
    "paused": "Pausiert",
    "paused_through_prefix": "Pausiert bis einschließlich ",
    "pending": "Ausstehend",
    "physical_adapter_unsupported": "Physischer Adapter nicht unterstützt",
    "physical_scheduling_blocked_or_unconfirmed": "Physische Steuerung gesperrt oder unbestätigt",
    "physical_scheduling_inhibited_native_safety_control": "Physische Steuerung gesperrt – integrierte Sicherheitssperre",
    "physical_scheduling_ready": "Physische Steuerung bereit",
    "physical_scheduling_sends_real_commands_when_enabled_in_vehicle_settings_simulation_and_adapter_preview_send_no_commands": "Physische Steuerung sendet echte Befehle, wenn sie in den Fahrzeugeinstellungen aktiviert ist. Simulation und Adaptertest senden keine Befehle.",
    "planned_departure": "Geplante Abfahrt",
    "planned_start_prefix": "Geplanter Start: ",
    "precondition_regardless_of_temperature_policy": "Klimatisieren unabhängig von der Temperaturregel",
    "preconditioning_duration_must_be_within_the_allowed_range": "Die Klimatisierungsdauer muss im zulässigen Bereich liegen.",
    "recorded_prefix": "Erfasst: ",
    "refresh": "Aktualisieren",
    "removing_the_return_leaves_the_cancelled_outbound_disabled_enable_it_separately_if_needed": "Wird die Rückfahrt entfernt, bleibt die abgesagte Hinfahrt deaktiviert. Bei Bedarf separat aktivieren.",
    "repeat_weekly": "Wöchentlich wiederholen",
    "reported_climate_mode_prefix": "Gemeldeter Klimamodus: ",
    "reported_outdoor_temperature_prefix": "Gemeldete Außentemperatur: ",
    "restart_check_vehicle_manually": "Neustart – Fahrzeug manuell prüfen",
    "restore_both_departures": "Beide Abfahrten wiederherstellen",
    "restore_outbound": "Hinfahrt wiederherstellen",
    "restore_return": "Rückfahrt wiederherstellen",
    "return": "Rückfahrt",
    "return_day": "Tag der Rückfahrt",
    "return_departure": "Abfahrt der Rückfahrt",
    "return_must_be_after_the_outbound_departure": "Die Rückfahrt muss nach der Hinfahrt stattfinden.",
    "return_prefix": "Rückfahrt: ",
    "return_time_is_not_valid_on_the_selected_date": "Rückfahrzeit am gewählten Datum ungültig.",
    "returned": "Zurückgekehrt",
    "round_trip": "Hin- und Rückfahrt",
    "safety_guard_or_authorization_changed_manual_control_retained": "Sicherheitssperre oder Berechtigung geändert; manuelle Kontrolle bleibt erforderlich",
    "same_day": "Gleicher Tag",
    "save": "Speichern",
    "scheduled_departures_check_dispatch_mode_in_settings_devices_services_vehicle_climate_scheduler": "Geplante Abfahrten · Betriebsmodus unter Einstellungen → Geräte & Dienste → Vehicle Climate Scheduler prüfen",
    "select_a_date_in_the_series_vcs_validates_the_date_and_climate_start_when_saving": "Datum in der Serie wählen. VCS prüft Datum und Klimatisierungsbeginn beim Speichern.",
    "select_a_start_date": "Startdatum wählen.",
    "select_at_least_one_weekday": "Mindestens einen Wochentag wählen.",
    "select_departure_time": "Abfahrtszeit wählen.",
    "selected_holidays": "Ausgewählte Feiertage",
    "series_paused_through": "Serie bis einschließlich {date} pausiert.",
    "settings_are_hidden_until_the_connection_is_restored": "Einstellungen bleiben bis zur Wiederherstellung der Verbindung ausgeblendet.",
    "show_dates_for": "Daten anzeigen für",
    "show_fewer_departures": "Weniger Abfahrten anzeigen",
    "show_inactive_departures": "Inaktive Abfahrten anzeigen",
    "show_more_departures": "Weitere Abfahrten anzeigen",
    "simulated_climate_running": "Simulierte Klimatisierung läuft",
    "simulated_start": "Simulierter Start",
    "simulation_off": "Simulation aus",
    "skip_holidays": "Feiertage überspringen",
    "skipped_before_arming": "Übersprungen – vor Aktivierung",
    "skipped_departure_expired": "Übersprungen – Abfahrt verstrichen",
    "skipped_duration_outside_10_30_minutes": "Übersprungen – Dauer außerhalb von 10–30 Minuten",
    "skipped_overlapping_activity": "Übersprungen – überlappende Aktivität",
    "skipped_safety_condition_or_duration": "Übersprungen – Sicherheitsbedingung oder Dauer",
    "skipped_safety_guard": "Übersprungen – Sicherheitssperre",
    "skipped_start_window_missed": "Übersprungen – Startzeitfenster verstrichen",
    "skipped_temperature_policy": "Übersprungen – Temperaturregel",
    "start_confirmed_prefix": "Start bestätigt: ",
    "start_date": "Startdatum",
    "start_recorded_awaiting_confirmation": "Start erfasst – Bestätigung ausstehend",
    "start_returned_but_session_continuity_not_confirmed_manual_check_required": "Startaktion zurückgekehrt, aber Sitzungskontinuität unbestätigt; manuelle Kontrolle erforderlich",
    "step_prefix": "Schritt ",
    "stop_attempt_recorded": "Stoppversuch erfasst",
    "stop_confirmed_prefix": "Stopp bestätigt: ",
    "stop_requested_prefix": "Stopp angefordert: ",
    "stop_window_missed_manual_control_retained": "Stoppzeitfenster verstrichen; manuelle Kontrolle bleibt erforderlich",
    "suggest_earliest_departure": "Früheste Abfahrt vorschlagen",
    "target_prefix": "Ziel: ",
    "temperature_basis_prefix": "Temperaturgrundlage: ",
    "temperature_c": "Temperatur °C",
    "temperature_difference_exceeds_tolerance": "Temperaturdifferenz überschreitet die Toleranz",
    "temperature_must_be_prefix": "Temperatur muss betragen ",
    "temperature_policy_overridden": "Temperaturregel außer Kraft gesetzt",
    "temperature_report_is_stale": "Temperaturdaten veraltet",
    "temperature_source_unavailable": "Temperaturquelle nicht verfügbar",
    "temperature_source_unavailable_2": "Temperaturquelle nicht verfügbar",
    "the_activity_remains_disabled": "Aktivität bleibt deaktiviert.",
    "the_entire_series_and_all_planned_occurrences_will_be_deleted": "Die gesamte Serie und alle geplanten Termine werden gelöscht.",
    "the_planned_departure_will_be_deleted": "Die geplante Abfahrt wird gelöscht.",
    "this_date_is_cancelled": "Dieses Datum ist abgesagt.",
    "timeout": "Zeitüberschreitung",
    "tolerance_prefix": "Toleranz: ",
    "uncertain_result_no_retry": "Ungewisses Ergebnis – kein erneuter Versuch",
    "uncertain_stop_no_retry": "Ungewisser Stopp – kein erneuter Versuch",
    "undo": "Rückgängig",
    "undo_cancellation": "Absage rückgängig machen",
    "unknown": "unbekannt",
    "vehicle_location_unavailable": "Fahrzeugstandort nicht verfügbar",
    "vehicle_tracker_cannot_be_uniquely_identified": "Fahrzeugtracker nicht eindeutig identifizierbar",
    "waiting_for_climate_start": "Warten auf Klimatisierungsbeginn",
    "waiting_for_integration_retrying_automatically": "Warten auf Integration. Automatischer Neuversuch…",
    "weather_cache_capacity_reached": "Kapazitätsgrenze des Wettercaches erreicht",
    "weather_forecast_is_stale": "Wetterprognose veraltet",
    "weekday_1": "Mo",
    "weekday_2": "Di",
    "weekday_3": "Mi",
    "weekday_4": "Do",
    "weekday_5": "Fr",
    "weekday_6": "Sa",
    "weekday_7": "So",
    "weekly": "Wöchentlich",
    "within_temperature_tolerance": "Innerhalb der Temperaturtoleranz"
  },
  "en": {
    "activities": "Activities",
    "activity_created": "Activity created.",
    "activity_deleted": "Activity deleted.",
    "activity_disabled": "Activity disabled.",
    "activity_enabled": "Activity enabled.",
    "adapter_preview_active": "Adapter preview active",
    "adapter_preview_active_no_commands_sent": "Adapter preview active – no commands sent",
    "adapter_preview_failed": "Adapter preview failed",
    "adapter_preview_passed_no_command_sent": "Adapter preview passed – no command sent",
    "add_new_activity": "+ New activity",
    "add_return": "Add return",
    "all_days": "All days",
    "allowed_prefix": "Allowed: ",
    "already_off": "Already off",
    "attempt_saved_result_unknown": "Attempt saved – result unknown",
    "automatic_resource_registration_requires_attention_in_ha_status_prefix": "Automatic resource registration requires attention in HA. Status: ",
    "automatic_stop_relinquished_check_vehicle": "Automatic stop relinquished – check vehicle",
    "both_departures": "Both departures",
    "both_departures_share_the_same_settings_holiday_rules_follow_the_outbound_date": "Both departures share the same settings. Holiday rules follow the outbound date.",
    "both_outbound_and_return_departures_will_be_deleted": "Both outbound and return departures will be deleted.",
    "cancel": "Cancel",
    "cancel_both_departures": "Cancel both departures",
    "cancel_outbound": "Cancel outbound",
    "cancel_return": "Cancel return",
    "cancel_this_occurrence": "Cancel this occurrence",
    "cancelled": "Cancelled",
    "change_operating_mode_in_settings_devices_services_vehicle_climate_scheduler": "Change operating mode in Settings → Devices & services → Vehicle Climate Scheduler.",
    "changes_affect_scheduling_these_actions_do_not_stop_an_ongoing_climate_session": "Changes affect scheduling. These actions do not stop an ongoing climate session.",
    "changes_saved": "Changes saved.",
    "check_date_time_temperature_and_duration_before_duplicating": "Check date, time, temperature and duration before duplicating.",
    "checked_holiday_rule_applies_unchecked_ordinary_day": "Checked = holiday rule applies. Unchecked = ordinary day.",
    "choices_apply_permanently_including_future_years_year_only_changes_displayed_dates": "Choices apply permanently, including future years. Year only changes displayed dates.",
    "choose_a_return_time_after_outbound_or_select_next_day": "Choose a return time after outbound, or select next day.",
    "choose_valid_date_time_duration_and_weekdays": "Choose valid date, time, duration and weekdays.",
    "climate_action_returned_vehicle_unconfirmed": "Climate action returned – vehicle unconfirmed",
    "climate_continuity_changed_manual_control_retained": "Climate continuity changed; manual control retained",
    "climate_reported_active": "Climate reported active",
    "climate_reported_off": "Climate reported off",
    "climate_start_is_too_soon": "Climate start is too soon.",
    "climate_start_must_be_at_least_60_seconds_in_the_future": "Climate start must be at least 60 seconds in the future.",
    "climate_start_prefix": "Climate start: ",
    "close": "Close",
    "completed_simulated": "Completed (simulated)",
    "copy": " (copy)",
    "could_not_undo_cancellation_prefix": "Could not undo cancellation: ",
    "delete_activity": "Delete activity?",
    "delete_activity_2": "Delete activity",
    "delete_both_departures": "Delete both departures",
    "delete_entire_series": "Delete entire series",
    "deletion_cannot_be_undone_history_is_retained_and_deletion_does_not_stop_an_ongoing_climate_session": "Deletion cannot be undone. History is retained, and deletion does not stop an ongoing climate session.",
    "departure": "Departure",
    "departure_is_in_the_past": "Departure is in the past.",
    "departure_prefix": "Departure: ",
    "departures": "Departures",
    "difference_prefix": "Difference: ",
    "disable_both_departures": "Disable both departures",
    "disable_departure": "Disable departure",
    "disable_series": "Disable series",
    "disabled": "Disabled",
    "disabled_2": " · Disabled",
    "dismiss_message": "Dismiss message",
    "duplicate_activity": "Duplicate activity",
    "duration_is_not_allowed_in_this_operating_mode": "Duration is not allowed in this operating mode.",
    "each_departure_can_be_changed_before_its_scheduled_climate_start_the_date_refers_to_the_outbound_trip_even_for_next_day_returns": "Each departure can be changed before its scheduled climate start. The date refers to the outbound trip, even for next-day returns.",
    "edit": "Edit",
    "edit_activity": "Edit activity",
    "edit_activity_prefix": "Edit activity: ",
    "enable_both_departures": "Enable both departures",
    "enable_departure": "Enable departure",
    "enable_series": "Enable series",
    "enabled": "Enabled",
    "end_date_cannot_precede_start_date": "End date cannot precede start date.",
    "end_date_optional_inclusive": "End date (optional, inclusive)",
    "end_pause": "End pause",
    "error": "Error",
    "external_weather_lookup_not_authorized_for_this_vehicle": "External weather lookup not authorized for this vehicle",
    "first_departure_prefix": "First departure: ",
    "first_departure_return_prefix": "First departure (return): ",
    "fixed_temperature_source": "Fixed temperature source",
    "forecast_not_measured_cabin_temperature": "Forecast, not measured cabin temperature",
    "forecast_outdoor_temperature_prefix": "Forecast outdoor temperature: ",
    "frontend_and_integration_versions_differ_refresh_the_browser_frontend_prefix": "Frontend and integration versions differ. Refresh the browser. Frontend: ",
    "gps_position_unavailable": "GPS position unavailable",
    "ha_action_returned_vehicle_unconfirmed": "HA action returned – vehicle unconfirmed",
    "ha_reports_active_climate_mode_physical_verification_required": "HA reports active climate mode – physical verification required",
    "ha_zone_temperature_source": "HA zone temperature source",
    "hide_inactive_departures": "Hide inactive departures",
    "history": "History",
    "holiday": "Holiday",
    "holiday_ascension_day": "Ascension Day",
    "holiday_boxing_day": "Boxing Day",
    "holiday_christmas_day": "Christmas Day",
    "holiday_constitution_day": "Constitution Day (Norway)",
    "holiday_easter_monday": "Easter Monday",
    "holiday_easter_sunday": "Easter Sunday",
    "holiday_good_friday": "Good Friday",
    "holiday_labour_day": "Labour Day",
    "holiday_maundy_thursday": "Maundy Thursday",
    "holiday_new_years_day": "New Year's Day",
    "holiday_rule_saved": "Holiday rule saved.",
    "holiday_whit_monday": "Whit Monday",
    "holiday_whit_sunday": "Whit Sunday",
    "holidays": "Holidays",
    "integration_prefix": "Integration: ",
    "invalid_gps_position": "Invalid GPS position",
    "invalid_temperature_mode": "Invalid temperature mode",
    "invalid_temperature_or_unit": "Invalid temperature or unit",
    "invalid_temperature_policy": "Invalid temperature policy",
    "invalid_temperature_source": "Invalid temperature source",
    "invalid_zone_mapping": "Invalid zone mapping",
    "loading": "Loading…",
    "location_report_is_stale": "Location report is stale",
    "manage_activities": "Manage activities",
    "manage_activity": "Manage activity",
    "manage_activity_prefix": "Manage activity: ",
    "manage_departure_prefix": "Manage departure: ",
    "met_forecast_at_vehicle_location": "MET – forecast at vehicle location",
    "minutes_before_departure": "Minutes before departure",
    "minutes_remaining": "minutes remaining",
    "multiple_mapped_zones_overlap": "Multiple mapped zones overlap",
    "name_optional": "Name (optional)",
    "new_activity": "New activity",
    "next_day": " next day",
    "next_day_2": "Next day",
    "no_climate_events_recorded": "No climate events recorded",
    "no_eligible_future_occurrences": "No eligible future occurrences.",
    "no_further_scheduled_starts": "No further scheduled starts",
    "no_planned_departures": "No planned departures",
    "no_scheduled_departures": "No scheduled departures",
    "no_temperature_restriction_calendar_controls": "No temperature restriction – calendar controls",
    "no_temperature_source_mapped_to_vehicle_zone": "No temperature source mapped to vehicle zone",
    "no_valid_forecast_at_climate_start": "No valid forecast at climate start",
    "no_valid_occurrence_on_this_date_or_scheduled_climate_start_has_passed": "No valid occurrence on this date, or scheduled climate start has passed.",
    "occurrence_cancelled": "Occurrence {date} cancelled.",
    "occurrence_cannot_be_changed_after_scheduled_climate_start": "Occurrence cannot be changed after scheduled climate start.",
    "occurrence_date": "Occurrence date",
    "occurrence_restored": "Cancellation for {date} removed.",
    "once": "Once",
    "other_vehicle_profiles_are_unaffected": "Other vehicle profiles are unaffected.",
    "outbound": "Outbound",
    "outbound_date": "Outbound date",
    "overrides_the_temperature_policy_only_never_safety_restrictions": "Overrides the temperature policy only, never safety restrictions.",
    "pause_ended": "Pause ended.",
    "pause_series": "Pause series",
    "pause_series_through": "Pause series through",
    "pause_through_prefix": "Pause through ",
    "paused": "Paused",
    "paused_through_prefix": "Paused through ",
    "pending": "Pending",
    "physical_adapter_unsupported": "Physical adapter unsupported",
    "physical_scheduling_blocked_or_unconfirmed": "Physical scheduling blocked or unconfirmed",
    "physical_scheduling_inhibited_native_safety_control": "Physical scheduling inhibited – native safety control",
    "physical_scheduling_ready": "Physical scheduling ready",
    "physical_scheduling_sends_real_commands_when_enabled_in_vehicle_settings_simulation_and_adapter_preview_send_no_commands": "Physical scheduling sends real commands when enabled in Vehicle settings. Simulation and adapter preview send no commands.",
    "planned_departure": "Planned departure",
    "planned_start_prefix": "Planned start: ",
    "precondition_regardless_of_temperature_policy": "Precondition regardless of temperature policy",
    "preconditioning_duration_must_be_within_the_allowed_range": "Preconditioning duration must be within the allowed range.",
    "recorded_prefix": "Recorded: ",
    "refresh": "Refresh",
    "removing_the_return_leaves_the_cancelled_outbound_disabled_enable_it_separately_if_needed": "Removing the return leaves the cancelled outbound disabled. Enable it separately if needed.",
    "repeat_weekly": "Repeat weekly",
    "reported_climate_mode_prefix": "Reported climate mode: ",
    "reported_outdoor_temperature_prefix": "Reported outdoor temperature: ",
    "restart_check_vehicle_manually": "Restart – check vehicle manually",
    "restore_both_departures": "Restore both departures",
    "restore_outbound": "Restore outbound",
    "restore_return": "Restore return",
    "return": "Return",
    "return_day": "Return day",
    "return_departure": "Return departure",
    "return_must_be_after_the_outbound_departure": "Return must be after the outbound departure.",
    "return_prefix": "Return: ",
    "return_time_is_not_valid_on_the_selected_date": "Return time is not valid on the selected date.",
    "returned": "Returned",
    "round_trip": "Round trip",
    "safety_guard_or_authorization_changed_manual_control_retained": "Safety guard or authorization changed; manual control retained",
    "same_day": "Same day",
    "save": "Save",
    "scheduled_departures_check_dispatch_mode_in_settings_devices_services_vehicle_climate_scheduler": "Scheduled departures · Check dispatch mode in Settings → Devices & services → Vehicle Climate Scheduler",
    "select_a_date_in_the_series_vcs_validates_the_date_and_climate_start_when_saving": "Select a date in the series. VCS validates the date and climate start when saving.",
    "select_a_start_date": "Select a start date.",
    "select_at_least_one_weekday": "Select at least one weekday.",
    "select_departure_time": "Select departure time.",
    "selected_holidays": "Selected holidays",
    "series_paused_through": "Series paused through {date}.",
    "settings_are_hidden_until_the_connection_is_restored": "Settings are hidden until the connection is restored.",
    "show_dates_for": "Show dates for",
    "show_fewer_departures": "Show fewer departures",
    "show_inactive_departures": "Show inactive departures",
    "show_more_departures": "Show more departures",
    "simulated_climate_running": "Simulated climate running",
    "simulated_start": "Simulated start",
    "simulation_off": "Simulation off",
    "skip_holidays": "Skip holidays",
    "skipped_before_arming": "Skipped – before arming",
    "skipped_departure_expired": "Skipped – departure expired",
    "skipped_duration_outside_10_30_minutes": "Skipped – duration outside 10–30 minutes",
    "skipped_overlapping_activity": "Skipped – overlapping activity",
    "skipped_safety_condition_or_duration": "Skipped – safety condition or duration",
    "skipped_safety_guard": "Skipped – safety guard",
    "skipped_start_window_missed": "Skipped – start window missed",
    "skipped_temperature_policy": "Skipped – temperature policy",
    "start_confirmed_prefix": "Start confirmed: ",
    "start_date": "Start date",
    "start_recorded_awaiting_confirmation": "Start recorded – awaiting confirmation",
    "start_returned_but_session_continuity_not_confirmed_manual_check_required": "Start returned but session continuity not confirmed; manual check required",
    "step_prefix": "step ",
    "stop_attempt_recorded": "Stop attempt recorded",
    "stop_confirmed_prefix": "Stop confirmed: ",
    "stop_requested_prefix": "Stop requested: ",
    "stop_window_missed_manual_control_retained": "Stop window missed; manual control retained",
    "suggest_earliest_departure": "Suggest earliest departure",
    "target_prefix": "Target: ",
    "temperature_basis_prefix": "Temperature basis: ",
    "temperature_c": "Temperature °C",
    "temperature_difference_exceeds_tolerance": "Temperature difference exceeds tolerance",
    "temperature_must_be_prefix": "Temperature must be ",
    "temperature_policy_overridden": "Temperature policy overridden",
    "temperature_report_is_stale": "Temperature report is stale",
    "temperature_source_unavailable": "Temperature source unavailable",
    "temperature_source_unavailable_2": "Temperature source unavailable",
    "the_activity_remains_disabled": "The activity remains disabled.",
    "the_entire_series_and_all_planned_occurrences_will_be_deleted": "The entire series and all planned occurrences will be deleted.",
    "the_planned_departure_will_be_deleted": "The planned departure will be deleted.",
    "this_date_is_cancelled": "This date is cancelled.",
    "timeout": "Timeout",
    "tolerance_prefix": "Tolerance: ",
    "uncertain_result_no_retry": "Uncertain result – no retry",
    "uncertain_stop_no_retry": "Uncertain stop – no retry",
    "undo": "Undo",
    "undo_cancellation": "Undo cancellation",
    "unknown": "unknown",
    "vehicle_location_unavailable": "Vehicle location unavailable",
    "vehicle_tracker_cannot_be_uniquely_identified": "Vehicle tracker cannot be uniquely identified",
    "waiting_for_climate_start": "Waiting for climate start",
    "waiting_for_integration_retrying_automatically": "Waiting for integration. Retrying automatically…",
    "weather_cache_capacity_reached": "Weather cache capacity reached",
    "weather_forecast_is_stale": "Weather forecast is stale",
    "weekday_1": "Mon",
    "weekday_2": "Tue",
    "weekday_3": "Wed",
    "weekday_4": "Thu",
    "weekday_5": "Fri",
    "weekday_6": "Sat",
    "weekday_7": "Sun",
    "weekly": "Weekly",
    "within_temperature_tolerance": "Within temperature tolerance"
  },
  "fr": {
    "activities": "Activités",
    "activity_created": "Activité créée.",
    "activity_deleted": "Activité supprimée.",
    "activity_disabled": "Activité désactivée.",
    "activity_enabled": "Activité activée.",
    "adapter_preview_active": "Test de l’adaptateur actif",
    "adapter_preview_active_no_commands_sent": "Test de l’adaptateur actif – aucune commande envoyée",
    "adapter_preview_failed": "Échec du test de l’adaptateur",
    "adapter_preview_passed_no_command_sent": "Test de l’adaptateur réussi – aucune commande envoyée",
    "add_new_activity": "+ Nouvelle activité",
    "add_return": "Ajouter un retour",
    "all_days": "Tous les jours",
    "allowed_prefix": "Autorisé : ",
    "already_off": "Déjà désactivée",
    "attempt_saved_result_unknown": "Tentative enregistrée – résultat inconnu",
    "automatic_resource_registration_requires_attention_in_ha_status_prefix": "Vérifiez l’enregistrement automatique de la ressource dans HA. État : ",
    "automatic_stop_relinquished_check_vehicle": "Arrêt automatique abandonné – vérifier le véhicule",
    "both_departures": "Les deux départs",
    "both_departures_share_the_same_settings_holiday_rules_follow_the_outbound_date": "Les deux départs utilisent les mêmes paramètres. Les règles des jours fériés suivent la date de l’aller.",
    "both_outbound_and_return_departures_will_be_deleted": "Les départs aller et retour seront supprimés.",
    "cancel": "Annuler",
    "cancel_both_departures": "Annuler les deux départs",
    "cancel_outbound": "Annuler l’aller",
    "cancel_return": "Annuler le retour",
    "cancel_this_occurrence": "Annuler cette occurrence",
    "cancelled": "Annulé",
    "change_operating_mode_in_settings_devices_services_vehicle_climate_scheduler": "Modifiez le mode de fonctionnement dans Paramètres → Appareils et services → Vehicle Climate Scheduler.",
    "changes_affect_scheduling_these_actions_do_not_stop_an_ongoing_climate_session": "Les modifications concernent la planification. Elles n’arrêtent pas une climatisation en cours.",
    "changes_saved": "Modifications enregistrées.",
    "check_date_time_temperature_and_duration_before_duplicating": "Vérifiez la date, l’heure, la température et la durée avant de dupliquer.",
    "checked_holiday_rule_applies_unchecked_ordinary_day": "Coché = la règle de jour férié s’applique. Décoché = jour ordinaire.",
    "choices_apply_permanently_including_future_years_year_only_changes_displayed_dates": "Les choix s’appliquent durablement, y compris les années suivantes. L’année ne modifie que les dates affichées.",
    "choose_a_return_time_after_outbound_or_select_next_day": "Choisissez une heure de retour après l’aller, ou sélectionnez le lendemain.",
    "choose_valid_date_time_duration_and_weekdays": "Choisissez une date, une heure, une durée et des jours de la semaine valides.",
    "climate_action_returned_vehicle_unconfirmed": "Action de climatisation terminée côté HA – état du véhicule non confirmé",
    "climate_continuity_changed_manual_control_retained": "Continuité de la climatisation modifiée ; contrôle manuel conservé",
    "climate_reported_active": "Climatisation signalée active",
    "climate_reported_off": "Climatisation signalée arrêtée",
    "climate_start_is_too_soon": "Le début de climatisation est trop proche.",
    "climate_start_must_be_at_least_60_seconds_in_the_future": "Le début de climatisation doit être dans au moins 60 secondes.",
    "climate_start_prefix": "Début de climatisation : ",
    "close": "Fermer",
    "completed_simulated": "Terminé (simulation)",
    "copy": " (copie)",
    "could_not_undo_cancellation_prefix": "Impossible d’annuler l’annulation : ",
    "delete_activity": "Supprimer l’activité ?",
    "delete_activity_2": "Supprimer l’activité",
    "delete_both_departures": "Supprimer les deux départs",
    "delete_entire_series": "Supprimer toute la série",
    "deletion_cannot_be_undone_history_is_retained_and_deletion_does_not_stop_an_ongoing_climate_session": "La suppression est irréversible. L’historique est conservé et la suppression n’arrête pas une climatisation en cours.",
    "departure": "Départ",
    "departure_is_in_the_past": "Le départ est déjà passé.",
    "departure_prefix": "Départ : ",
    "departures": "Départs",
    "difference_prefix": "Écart : ",
    "disable_both_departures": "Désactiver les deux départs",
    "disable_departure": "Désactiver le départ",
    "disable_series": "Désactiver la série",
    "disabled": "Désactivé",
    "disabled_2": " · Désactivé",
    "dismiss_message": "Fermer le message",
    "duplicate_activity": "Dupliquer l’activité",
    "duration_is_not_allowed_in_this_operating_mode": "La durée n’est pas autorisée dans ce mode de fonctionnement.",
    "each_departure_can_be_changed_before_its_scheduled_climate_start_the_date_refers_to_the_outbound_trip_even_for_next_day_returns": "Chaque départ peut être modifié avant son début de climatisation prévu. La date correspond à l’aller, même si le retour est le lendemain.",
    "edit": "Modifier",
    "edit_activity": "Modifier l’activité",
    "edit_activity_prefix": "Modifier l’activité : ",
    "enable_both_departures": "Activer les deux départs",
    "enable_departure": "Activer le départ",
    "enable_series": "Activer la série",
    "enabled": "Activé",
    "end_date_cannot_precede_start_date": "La date de fin ne peut pas précéder la date de début.",
    "end_date_optional_inclusive": "Date de fin (facultative, incluse)",
    "end_pause": "Terminer la pause",
    "error": "Erreur",
    "external_weather_lookup_not_authorized_for_this_vehicle": "Les requêtes météo externes ne sont pas autorisées pour ce véhicule",
    "first_departure_prefix": "Premier départ : ",
    "first_departure_return_prefix": "Premier départ (retour) : ",
    "fixed_temperature_source": "Source de température fixe",
    "forecast_not_measured_cabin_temperature": "Prévision, pas une mesure de la température de l’habitacle",
    "forecast_outdoor_temperature_prefix": "Température extérieure prévue : ",
    "frontend_and_integration_versions_differ_refresh_the_browser_frontend_prefix": "Les versions du frontal et de l’intégration diffèrent. Actualisez le navigateur. Frontal : ",
    "gps_position_unavailable": "Position GPS indisponible",
    "ha_action_returned_vehicle_unconfirmed": "Action HA terminée – état du véhicule non confirmé",
    "ha_reports_active_climate_mode_physical_verification_required": "HA signale un mode de climatisation actif – vérification physique nécessaire",
    "ha_zone_temperature_source": "Source de température de zone HA",
    "hide_inactive_departures": "Masquer les départs inactifs",
    "history": "Historique",
    "holiday": "Jour férié",
    "holiday_ascension_day": "Ascension",
    "holiday_boxing_day": "Lendemain de Noël",
    "holiday_christmas_day": "Noël",
    "holiday_constitution_day": "Jour de la Constitution (Norvège)",
    "holiday_easter_monday": "Lundi de Pâques",
    "holiday_easter_sunday": "Dimanche de Pâques",
    "holiday_good_friday": "Vendredi saint",
    "holiday_labour_day": "Fête du Travail",
    "holiday_maundy_thursday": "Jeudi saint",
    "holiday_new_years_day": "Jour de l’An",
    "holiday_rule_saved": "Règle de jour férié enregistrée.",
    "holiday_whit_monday": "Lundi de Pentecôte",
    "holiday_whit_sunday": "Dimanche de Pentecôte",
    "holidays": "Jours fériés",
    "integration_prefix": "Intégration : ",
    "invalid_gps_position": "Position GPS invalide",
    "invalid_temperature_mode": "Mode de température invalide",
    "invalid_temperature_or_unit": "Température ou unité invalide",
    "invalid_temperature_policy": "Règle de température invalide",
    "invalid_temperature_source": "Source de température invalide",
    "invalid_zone_mapping": "Association de zone invalide",
    "loading": "Chargement…",
    "location_report_is_stale": "Données de position obsolètes",
    "manage_activities": "Gérer les activités",
    "manage_activity": "Gérer l’activité",
    "manage_activity_prefix": "Gérer l’activité : ",
    "manage_departure_prefix": "Gérer le départ : ",
    "met_forecast_at_vehicle_location": "MET – prévision à la position du véhicule",
    "minutes_before_departure": "Minutes avant le départ",
    "minutes_remaining": "minutes restantes",
    "multiple_mapped_zones_overlap": "Plusieurs zones associées se chevauchent",
    "name_optional": "Nom (facultatif)",
    "new_activity": "Nouvelle activité",
    "next_day": " le lendemain",
    "next_day_2": "Le lendemain",
    "no_climate_events_recorded": "Aucun événement de climatisation enregistré",
    "no_eligible_future_occurrences": "Aucune occurrence future admissible.",
    "no_further_scheduled_starts": "Aucun autre démarrage prévu",
    "no_planned_departures": "Aucun départ prévu",
    "no_scheduled_departures": "Aucun départ planifié",
    "no_temperature_restriction_calendar_controls": "Aucune restriction de température – selon le calendrier",
    "no_temperature_source_mapped_to_vehicle_zone": "Aucune source de température associée à la zone du véhicule",
    "no_valid_forecast_at_climate_start": "Aucune prévision valide au début de la climatisation",
    "no_valid_occurrence_on_this_date_or_scheduled_climate_start_has_passed": "Aucune occurrence valide à cette date ou début de climatisation prévu déjà passé.",
    "occurrence_cancelled": "Occurrence du {date} annulée.",
    "occurrence_cannot_be_changed_after_scheduled_climate_start": "L’occurrence ne peut plus être modifiée après le début de climatisation prévu.",
    "occurrence_date": "Date de l’occurrence",
    "occurrence_restored": "Annulation du {date} levée.",
    "once": "Une fois",
    "other_vehicle_profiles_are_unaffected": "Les autres profils de véhicules ne sont pas affectés.",
    "outbound": "Aller",
    "outbound_date": "Date de l’aller",
    "overrides_the_temperature_policy_only_never_safety_restrictions": "Contourne uniquement la règle de température, jamais les restrictions de sécurité.",
    "pause_ended": "Pause terminée.",
    "pause_series": "Mettre la série en pause",
    "pause_series_through": "Mettre la série en pause jusqu’au",
    "pause_through_prefix": "Pause jusqu’au ",
    "paused": "En pause",
    "paused_through_prefix": "En pause jusqu’au ",
    "pending": "En attente",
    "physical_adapter_unsupported": "Adaptateur physique non pris en charge",
    "physical_scheduling_blocked_or_unconfirmed": "Planification physique bloquée ou non confirmée",
    "physical_scheduling_inhibited_native_safety_control": "Planification physique inhibée – sécurité intégrée",
    "physical_scheduling_ready": "Planification physique prête",
    "physical_scheduling_sends_real_commands_when_enabled_in_vehicle_settings_simulation_and_adapter_preview_send_no_commands": "La planification physique envoie de vraies commandes lorsqu’elle est activée dans les paramètres du véhicule. La simulation et le test de l’adaptateur n’envoient aucune commande.",
    "planned_departure": "Départ prévu",
    "planned_start_prefix": "Démarrage prévu : ",
    "precondition_regardless_of_temperature_policy": "Préconditionner indépendamment de la règle de température",
    "preconditioning_duration_must_be_within_the_allowed_range": "La durée de préconditionnement doit rester dans la plage autorisée.",
    "recorded_prefix": "Enregistré : ",
    "refresh": "Actualiser",
    "removing_the_return_leaves_the_cancelled_outbound_disabled_enable_it_separately_if_needed": "La suppression du retour laisse l’aller annulé désactivé. Réactivez-le séparément si nécessaire.",
    "repeat_weekly": "Répéter chaque semaine",
    "reported_climate_mode_prefix": "Mode de climatisation signalé : ",
    "reported_outdoor_temperature_prefix": "Température extérieure signalée : ",
    "restart_check_vehicle_manually": "Redémarrage – vérifier le véhicule manuellement",
    "restore_both_departures": "Rétablir les deux départs",
    "restore_outbound": "Rétablir l’aller",
    "restore_return": "Rétablir le retour",
    "return": "Retour",
    "return_day": "Jour du retour",
    "return_departure": "Départ du retour",
    "return_must_be_after_the_outbound_departure": "Le retour doit avoir lieu après le départ de l’aller.",
    "return_prefix": "Retour : ",
    "return_time_is_not_valid_on_the_selected_date": "L’heure de retour n’est pas valide à la date choisie.",
    "returned": "Retour obtenu",
    "round_trip": "Aller-retour",
    "safety_guard_or_authorization_changed_manual_control_retained": "Sécurité ou autorisation modifiée ; contrôle manuel conservé",
    "same_day": "Même jour",
    "save": "Enregistrer",
    "scheduled_departures_check_dispatch_mode_in_settings_devices_services_vehicle_climate_scheduler": "Départs planifiés · Vérifiez le mode dans Paramètres → Appareils et services → Vehicle Climate Scheduler",
    "select_a_date_in_the_series_vcs_validates_the_date_and_climate_start_when_saving": "Choisissez une date de la série. VCS vérifie la date et le début de climatisation lors de l’enregistrement.",
    "select_a_start_date": "Choisissez une date de début.",
    "select_at_least_one_weekday": "Choisissez au moins un jour de la semaine.",
    "select_departure_time": "Choisissez une heure de départ.",
    "selected_holidays": "Jours fériés sélectionnés",
    "series_paused_through": "Série en pause jusqu’au {date} inclus.",
    "settings_are_hidden_until_the_connection_is_restored": "Les paramètres restent masqués jusqu’au rétablissement de la connexion.",
    "show_dates_for": "Afficher les dates pour",
    "show_fewer_departures": "Afficher moins de départs",
    "show_inactive_departures": "Afficher les départs inactifs",
    "show_more_departures": "Afficher plus de départs",
    "simulated_climate_running": "Climatisation simulée en cours",
    "simulated_start": "Démarrage simulé",
    "simulation_off": "Simulation désactivée",
    "skip_holidays": "Ignorer les jours fériés",
    "skipped_before_arming": "Ignoré – avant activation",
    "skipped_departure_expired": "Ignoré – départ passé",
    "skipped_duration_outside_10_30_minutes": "Ignoré – durée hors de 10–30 minutes",
    "skipped_overlapping_activity": "Ignoré – activité concomitante",
    "skipped_safety_condition_or_duration": "Ignoré – condition de sécurité ou durée",
    "skipped_safety_guard": "Ignoré – blocage de sécurité",
    "skipped_start_window_missed": "Ignoré – créneau de démarrage dépassé",
    "skipped_temperature_policy": "Ignoré – règle de température",
    "start_confirmed_prefix": "Démarrage confirmé : ",
    "start_date": "Date de début",
    "start_recorded_awaiting_confirmation": "Démarrage enregistré – en attente de confirmation",
    "start_returned_but_session_continuity_not_confirmed_manual_check_required": "Action de démarrage terminée, mais continuité de session non confirmée ; vérification manuelle nécessaire",
    "step_prefix": "pas ",
    "stop_attempt_recorded": "Tentative d’arrêt enregistrée",
    "stop_confirmed_prefix": "Arrêt confirmé : ",
    "stop_requested_prefix": "Arrêt demandé : ",
    "stop_window_missed_manual_control_retained": "Créneau d’arrêt dépassé ; contrôle manuel conservé",
    "suggest_earliest_departure": "Proposer le départ le plus tôt",
    "target_prefix": "Cible : ",
    "temperature_basis_prefix": "Source des données de température : ",
    "temperature_c": "Température °C",
    "temperature_difference_exceeds_tolerance": "L’écart de température dépasse la tolérance",
    "temperature_must_be_prefix": "La température doit être de ",
    "temperature_policy_overridden": "Règle de température contournée",
    "temperature_report_is_stale": "Données de température obsolètes",
    "temperature_source_unavailable": "Source de température indisponible",
    "temperature_source_unavailable_2": "Source de température indisponible",
    "the_activity_remains_disabled": "L’activité reste désactivée.",
    "the_entire_series_and_all_planned_occurrences_will_be_deleted": "Toute la série et toutes ses occurrences planifiées seront supprimées.",
    "the_planned_departure_will_be_deleted": "Le départ prévu sera supprimé.",
    "this_date_is_cancelled": "Cette date est annulée.",
    "timeout": "Délai dépassé",
    "tolerance_prefix": "Tolérance : ",
    "uncertain_result_no_retry": "Résultat incertain – aucune nouvelle tentative",
    "uncertain_stop_no_retry": "Arrêt incertain – aucune nouvelle tentative",
    "undo": "Annuler l’action",
    "undo_cancellation": "Rétablir le départ annulé",
    "unknown": "inconnu",
    "vehicle_location_unavailable": "Position du véhicule indisponible",
    "vehicle_tracker_cannot_be_uniquely_identified": "Traceur du véhicule impossible à identifier de manière unique",
    "waiting_for_climate_start": "En attente du début de climatisation",
    "waiting_for_integration_retrying_automatically": "En attente de l’intégration. Nouvelle tentative automatique…",
    "weather_cache_capacity_reached": "Capacité maximale du cache météo atteinte",
    "weather_forecast_is_stale": "Prévision météo obsolète",
    "weekday_1": "Lun.",
    "weekday_2": "Mar.",
    "weekday_3": "Mer.",
    "weekday_4": "Jeu.",
    "weekday_5": "Ven.",
    "weekday_6": "Sam.",
    "weekday_7": "Dim.",
    "weekly": "Chaque semaine",
    "within_temperature_tolerance": "Dans la tolérance de température"
  },
  "nb": {
    "activities": "Aktiviteter",
    "activity_created": "Aktiviteten er opprettet.",
    "activity_deleted": "Aktiviteten er slettet.",
    "activity_disabled": "Aktiviteten er deaktivert.",
    "activity_enabled": "Aktiviteten er reaktivert.",
    "adapter_preview_active": "Adaptertest aktiv",
    "adapter_preview_active_no_commands_sent": "Adaptertest aktiv – ingen kommandoer sendes",
    "adapter_preview_failed": "Adaptertest feilet",
    "adapter_preview_passed_no_command_sent": "Adaptertest godkjent – ingen kommando sendt",
    "add_new_activity": "+ Ny aktivitet",
    "add_return": "Legg til retur",
    "all_days": "Alle dager",
    "allowed_prefix": "Tillatt: ",
    "already_off": "Allerede avslått",
    "attempt_saved_result_unknown": "Forsøk lagret – resultat ukjent",
    "automatic_resource_registration_requires_attention_in_ha_status_prefix": "Automatisk ressursregistrering krever kontroll i HA. Status: ",
    "automatic_stop_relinquished_check_vehicle": "Automatisk stopp frafalt – kontroller bilen",
    "both_departures": "Begge reiser",
    "both_departures_share_the_same_settings_holiday_rules_follow_the_outbound_date": "Begge reisene bruker samme innstillinger. Helligdagsregelen følger utreisedatoen.",
    "both_outbound_and_return_departures_will_be_deleted": "Både utreise og retur slettes.",
    "cancel": "Avbryt",
    "cancel_both_departures": "Avlys begge reiser",
    "cancel_outbound": "Avlys utreise",
    "cancel_return": "Avlys retur",
    "cancel_this_occurrence": "Avlys denne forekomsten",
    "cancelled": "Avlyst",
    "change_operating_mode_in_settings_devices_services_vehicle_climate_scheduler": "Styringsmodus endres i Innstillinger → Enheter og tjenester → Vehicle Climate Scheduler.",
    "changes_affect_scheduling_these_actions_do_not_stop_an_ongoing_climate_session": "Endringene gjelder planlegging. En pågående klimasesjon stoppes ikke av disse valgene.",
    "changes_saved": "Endringene er lagret.",
    "check_date_time_temperature_and_duration_before_duplicating": "Kontroller dato, tid, temperatur og varighet før du dupliserer.",
    "checked_holiday_rule_applies_unchecked_ordinary_day": "Avkrysset = helligdagsregelen gjelder. Ikke avkrysset = ordinær dag.",
    "choices_apply_permanently_including_future_years_year_only_changes_displayed_dates": "Valgene gjelder permanent, også kommende år. Året endrer bare viste datoer.",
    "choose_a_return_time_after_outbound_or_select_next_day": "Velg en returtid etter utreisen, eller velg neste dag.",
    "choose_valid_date_time_duration_and_weekdays": "Velg gyldig dato, tid, varighet og ukedager.",
    "climate_action_returned_vehicle_unconfirmed": "Klimahandling returnert – bilstatus ubekreftet",
    "climate_continuity_changed_manual_control_retained": "Klimastatus endret. Kontroller bilen manuelt.",
    "climate_reported_active": "Klimatisering rapportert aktiv",
    "climate_reported_off": "Klimatisering rapportert avslått",
    "climate_start_is_too_soon": "Klimastart ligger for nær i tid.",
    "climate_start_must_be_at_least_60_seconds_in_the_future": "Klimastart må ligge minst 60 sekunder frem i tid.",
    "climate_start_prefix": "Klimastart: ",
    "close": "Lukk",
    "completed_simulated": "Fullført (simulert)",
    "copy": " (kopi)",
    "could_not_undo_cancellation_prefix": "Kunne ikke angre avlysningen: ",
    "delete_activity": "Slette aktivitet?",
    "delete_activity_2": "Slett aktivitet",
    "delete_both_departures": "Slett begge reiser",
    "delete_entire_series": "Slett hele serien",
    "deletion_cannot_be_undone_history_is_retained_and_deletion_does_not_stop_an_ongoing_climate_session": "Sletting kan ikke angres. Historikken beholdes, og en pågående klimasesjon stoppes ikke av slettingen.",
    "departure": "Avreise",
    "departure_is_in_the_past": "Avreisen er passert.",
    "departure_prefix": "Avreise: ",
    "departures": "Avreiser",
    "difference_prefix": "Forskjell: ",
    "disable_both_departures": "Deaktiver begge reiser",
    "disable_departure": "Deaktiver avreisen",
    "disable_series": "Deaktiver serien",
    "disabled": "Deaktivert",
    "disabled_2": " · Inaktiv",
    "dismiss_message": "Lukk melding",
    "duplicate_activity": "Dupliser aktivitet",
    "duration_is_not_allowed_in_this_operating_mode": "Varigheten er ikke tillatt for denne styringsmodusen.",
    "each_departure_can_be_changed_before_its_scheduled_climate_start_the_date_refers_to_the_outbound_trip_even_for_next_day_returns": "Du kan endre hver avreise separat før dens planlagte klimastart. Datoen gjelder utreisen, også når returen er neste dag.",
    "edit": "Rediger",
    "edit_activity": "Rediger aktivitet",
    "edit_activity_prefix": "Rediger aktivitet: ",
    "enable_both_departures": "Aktiver begge reiser",
    "enable_departure": "Reaktiver avreisen",
    "enable_series": "Reaktiver serien",
    "enabled": "Aktiv",
    "end_date_cannot_precede_start_date": "Sluttdato kan ikke være før startdato.",
    "end_date_optional_inclusive": "Sluttdato (valgfri, inklusive)",
    "end_pause": "Avslutt pause",
    "error": "Feil",
    "external_weather_lookup_not_authorized_for_this_vehicle": "Eksternt væroppslag er ikke godkjent for denne bilen",
    "first_departure_prefix": "Første avreise: ",
    "first_departure_return_prefix": "Første avreise (retur): ",
    "fixed_temperature_source": "Fast temperaturkilde",
    "forecast_not_measured_cabin_temperature": "Prognose, ikke målt kupétemperatur",
    "forecast_outdoor_temperature_prefix": "Prognosert utetemperatur: ",
    "frontend_and_integration_versions_differ_refresh_the_browser_frontend_prefix": "Frontend og integrasjon har ulik versjon. Oppdater nettleseren. Frontend: ",
    "gps_position_unavailable": "GPS-posisjon mangler",
    "ha_action_returned_vehicle_unconfirmed": "HA-handling returnert – bilstatus ubekreftet",
    "ha_reports_active_climate_mode_physical_verification_required": "HA rapporterer klimamodus aktiv – fysisk kontroll nødvendig",
    "ha_zone_temperature_source": "Temperaturkilde for HA-sone",
    "hide_inactive_departures": "Skjul inaktive avreiser",
    "history": "Historikk",
    "holiday": "Helligdag",
    "holiday_ascension_day": "Kristi himmelfartsdag",
    "holiday_boxing_day": "Andre juledag",
    "holiday_christmas_day": "Første juledag",
    "holiday_constitution_day": "17. mai",
    "holiday_easter_monday": "Andre påskedag",
    "holiday_easter_sunday": "Første påskedag",
    "holiday_good_friday": "Langfredag",
    "holiday_labour_day": "1. mai",
    "holiday_maundy_thursday": "Skjærtorsdag",
    "holiday_new_years_day": "Første nyttårsdag",
    "holiday_rule_saved": "Helligdagsregelen er lagret.",
    "holiday_whit_monday": "Andre pinsedag",
    "holiday_whit_sunday": "Første pinsedag",
    "holidays": "Helligdager",
    "integration_prefix": "Integrasjon: ",
    "invalid_gps_position": "Ugyldig GPS-posisjon",
    "invalid_temperature_mode": "Ugyldig temperaturmodus",
    "invalid_temperature_or_unit": "Ugyldig temperaturverdi eller enhet",
    "invalid_temperature_policy": "Ugyldig temperaturregel",
    "invalid_temperature_source": "Ugyldig temperaturkilde",
    "invalid_zone_mapping": "Ugyldig sonetilknytning",
    "loading": "Laster…",
    "location_report_is_stale": "Posisjonsdata er for gamle",
    "manage_activities": "Administrer aktiviteter",
    "manage_activity": "Administrer aktivitet",
    "manage_activity_prefix": "Administrer aktivitet: ",
    "manage_departure_prefix": "Administrer avreise: ",
    "met_forecast_at_vehicle_location": "MET – prognose ved bilens posisjon",
    "minutes_before_departure": "Minutter før avreise",
    "minutes_remaining": "minutter gjenstår",
    "multiple_mapped_zones_overlap": "Flere tilordnede soner overlapper",
    "name_optional": "Navn (valgfritt)",
    "new_activity": "Ny aktivitet",
    "next_day": " neste dag",
    "next_day_2": "Neste dag",
    "no_climate_events_recorded": "Ingen klimahendelser registrert",
    "no_eligible_future_occurrences": "Ingen gyldige fremtidige forekomster.",
    "no_further_scheduled_starts": "Ingen flere planlagte starter",
    "no_planned_departures": "Ingen planlagte avreiser",
    "no_scheduled_departures": "Ingen planlagte avreiser",
    "no_temperature_restriction_calendar_controls": "Ingen temperaturbegrensning – kalenderen styrer",
    "no_temperature_source_mapped_to_vehicle_zone": "Ingen temperaturkilde for bilens sone",
    "no_valid_forecast_at_climate_start": "Ingen gyldig værprognose ved klimastart",
    "no_valid_occurrence_on_this_date_or_scheduled_climate_start_has_passed": "Datoen har ingen gyldig forekomst, eller planlagt klimastart er passert.",
    "occurrence_cancelled": "Forekomsten {date} er avlyst.",
    "occurrence_cannot_be_changed_after_scheduled_climate_start": "Forekomsten kan ikke endres etter planlagt klimastart.",
    "occurrence_date": "Dato for enkeltforekomst",
    "occurrence_restored": "Avlysningen for {date} er opphevet.",
    "once": "Én gang",
    "other_vehicle_profiles_are_unaffected": "Andre bilprofiler påvirkes ikke.",
    "outbound": "Utreise",
    "outbound_date": "Dato for utreisen",
    "overrides_the_temperature_policy_only_never_safety_restrictions": "Overstyrer kun temperaturregelen, aldri sikkerhetssperrene.",
    "pause_ended": "Pausen er avsluttet.",
    "pause_series": "Sett serien på pause",
    "pause_series_through": "Pause serien til og med",
    "pause_through_prefix": "Pause til og med ",
    "paused": "Pauset",
    "paused_through_prefix": "Pauset til og med ",
    "pending": "Uavklart",
    "physical_adapter_unsupported": "Fysisk adapter ikke støttet",
    "physical_scheduling_blocked_or_unconfirmed": "Fysisk styring sperret eller ubekreftet",
    "physical_scheduling_inhibited_native_safety_control": "Fysisk styring sperret – intern sikkerhetssperre",
    "physical_scheduling_ready": "Fysisk kalenderstyring klar",
    "physical_scheduling_sends_real_commands_when_enabled_in_vehicle_settings_simulation_and_adapter_preview_send_no_commands": "Fysisk styring sender ekte kommandoer når aktivert i Bilinnstillinger. Simulering og adaptertest sender ingen kommandoer.",
    "planned_departure": "Planlagt avreise",
    "planned_start_prefix": "Planlagt start: ",
    "precondition_regardless_of_temperature_policy": "Klimatiser uavhengig av temperaturregelen",
    "preconditioning_duration_must_be_within_the_allowed_range": "Klimatiseringstid må være innenfor tillatt intervall.",
    "recorded_prefix": "Registrert: ",
    "refresh": "Oppdater",
    "removing_the_return_leaves_the_cancelled_outbound_disabled_enable_it_separately_if_needed": "Hvis returen fjernes, forblir den avlyste utreisen deaktivert. Reaktiver den separat ved behov.",
    "repeat_weekly": "Gjentas ukentlig",
    "reported_climate_mode_prefix": "Rapportert klimamodus: ",
    "reported_outdoor_temperature_prefix": "Rapportert utetemperatur: ",
    "restart_check_vehicle_manually": "Omstart – kontroller bilen manuelt",
    "restore_both_departures": "Reaktiver begge reiser",
    "restore_outbound": "Reaktiver utreise",
    "restore_return": "Reaktiver retur",
    "return": "Retur",
    "return_day": "Returdato",
    "return_departure": "Avreise for retur",
    "return_must_be_after_the_outbound_departure": "Returen må være etter utreisen.",
    "return_prefix": "Retur: ",
    "return_time_is_not_valid_on_the_selected_date": "Returtiden er ikke gyldig på valgt dato.",
    "returned": "Returnert",
    "round_trip": "Tur og retur",
    "safety_guard_or_authorization_changed_manual_control_retained": "Sikkerhetssperre eller autorisasjon endret. Kontroller bilen manuelt.",
    "same_day": "Samme dag",
    "save": "Lagre",
    "scheduled_departures_check_dispatch_mode_in_settings_devices_services_vehicle_climate_scheduler": "Planlagte avreiser · Kontroller styringsmodus i Innstillinger → Enheter og tjenester → Vehicle Climate Scheduler",
    "select_a_date_in_the_series_vcs_validates_the_date_and_climate_start_when_saving": "Velg en dato i serien. VCS kontrollerer dato og klimastart ved lagring.",
    "select_a_start_date": "Velg startdato.",
    "select_at_least_one_weekday": "Velg minst én ukedag.",
    "select_departure_time": "Velg avreisetid.",
    "selected_holidays": "Utvalgte helligdager",
    "series_paused_through": "Serien er pauset til og med {date}.",
    "settings_are_hidden_until_the_connection_is_restored": "Viser ingen utdaterte innstillinger mens tilkoblingen gjenopprettes.",
    "show_dates_for": "Vis datoer for",
    "show_fewer_departures": "Vis færre avreiser",
    "show_inactive_departures": "Vis inaktive avreiser",
    "show_more_departures": "Vis flere avreiser",
    "simulated_climate_running": "Simulert klimatisering pågår",
    "simulated_start": "Simulert start",
    "simulation_off": "Simulering av",
    "skip_holidays": "Utelat helligdager",
    "skipped_before_arming": "Utelatt – før aktivering",
    "skipped_departure_expired": "Utelatt – avreise passert",
    "skipped_duration_outside_10_30_minutes": "Utelatt – varighet utenfor 10–30 minutter",
    "skipped_overlapping_activity": "Utelatt – overlappende aktivitet",
    "skipped_safety_condition_or_duration": "Utelatt – sikkerhetsbetingelse eller varighet",
    "skipped_safety_guard": "Utelatt – sikkerhetssperre",
    "skipped_start_window_missed": "Utelatt – oppstartsvindu passert",
    "skipped_temperature_policy": "Utelatt – temperaturregel",
    "start_confirmed_prefix": "Oppstart bekreftet: ",
    "start_date": "Startdato",
    "start_recorded_awaiting_confirmation": "Oppstart registrert – venter på bekreftelse",
    "start_returned_but_session_continuity_not_confirmed_manual_check_required": "Oppstart returnerte, men sammenhengende klimastatus er ubekreftet. Kontroller bilen.",
    "step_prefix": "trinn ",
    "stop_attempt_recorded": "Stoppforsøk registrert",
    "stop_confirmed_prefix": "Stopp bekreftet: ",
    "stop_requested_prefix": "Stoppkommando: ",
    "stop_window_missed_manual_control_retained": "Tidsvindu for stopp passert. Kontroller bilen manuelt.",
    "suggest_earliest_departure": "Foreslå tidligste avreise",
    "target_prefix": "Mål: ",
    "temperature_basis_prefix": "Temperaturgrunnlag: ",
    "temperature_c": "Temperatur °C",
    "temperature_difference_exceeds_tolerance": "Temperaturforskjellen overstiger toleransen",
    "temperature_must_be_prefix": "Temperaturen må være ",
    "temperature_policy_overridden": "Temperaturregelen overstyrt",
    "temperature_report_is_stale": "Temperaturdata er for gamle",
    "temperature_source_unavailable": "Temperaturkilde utilgjengelig",
    "temperature_source_unavailable_2": "Temperaturkilden er utilgjengelig",
    "the_activity_remains_disabled": "Aktiviteten forblir inaktiv.",
    "the_entire_series_and_all_planned_occurrences_will_be_deleted": "Hele serien og alle planlagte forekomster slettes.",
    "the_planned_departure_will_be_deleted": "Den planlagte avreisen slettes.",
    "this_date_is_cancelled": "Denne datoen er avlyst.",
    "timeout": "Tidsavbrudd",
    "tolerance_prefix": "Toleranse: ",
    "uncertain_result_no_retry": "Usikkert resultat – ingen gjentakelse",
    "uncertain_stop_no_retry": "Usikkert stoppresultat – ingen gjentakelse",
    "undo": "Angre",
    "undo_cancellation": "Angre avlysning",
    "unknown": "ukjent",
    "vehicle_location_unavailable": "Bilens posisjon er utilgjengelig",
    "vehicle_tracker_cannot_be_uniquely_identified": "Bilens posisjonsentitet kan ikke identifiseres entydig",
    "waiting_for_climate_start": "Avventer klimastart",
    "waiting_for_integration_retrying_automatically": "Venter på integrasjonen. Prøver igjen automatisk…",
    "weather_cache_capacity_reached": "Værmellomlageret har nådd kapasitetsgrensen",
    "weather_forecast_is_stale": "Værprognosen er for gammel",
    "weekday_1": "Man",
    "weekday_2": "Tir",
    "weekday_3": "Ons",
    "weekday_4": "Tor",
    "weekday_5": "Fre",
    "weekday_6": "Lør",
    "weekday_7": "Søn",
    "weekly": "Ukentlig",
    "within_temperature_tolerance": "Innenfor temperaturtoleransen"
  },
  "sv": {
    "activities": "Aktiviteter",
    "activity_created": "Aktiviteten har skapats.",
    "activity_deleted": "Aktiviteten har tagits bort.",
    "activity_disabled": "Aktiviteten har inaktiverats.",
    "activity_enabled": "Aktiviteten har aktiverats.",
    "adapter_preview_active": "Adaptertest aktivt",
    "adapter_preview_active_no_commands_sent": "Adaptertest aktivt – inga kommandon skickas",
    "adapter_preview_failed": "Adaptertest misslyckades",
    "adapter_preview_passed_no_command_sent": "Adaptertest godkänt – inget kommando skickades",
    "add_new_activity": "+ Ny aktivitet",
    "add_return": "Lägg till returresa",
    "all_days": "Alla dagar",
    "allowed_prefix": "Tillåtet: ",
    "already_off": "Redan avstängd",
    "attempt_saved_result_unknown": "Försök sparat – resultat okänt",
    "automatic_resource_registration_requires_attention_in_ha_status_prefix": "Automatisk resursregistrering behöver åtgärdas i HA. Status: ",
    "automatic_stop_relinquished_check_vehicle": "Automatiskt stopp avstås – kontrollera bilen",
    "both_departures": "Båda avresorna",
    "both_departures_share_the_same_settings_holiday_rules_follow_the_outbound_date": "Båda avresorna använder samma inställningar. Helgdagsregler följer utresans datum.",
    "both_outbound_and_return_departures_will_be_deleted": "Både utrese- och returavgången tas bort.",
    "cancel": "Avbryt",
    "cancel_both_departures": "Ställ in båda avresorna",
    "cancel_outbound": "Ställ in utresan",
    "cancel_return": "Ställ in returresan",
    "cancel_this_occurrence": "Ställ in denna förekomst",
    "cancelled": "Inställd",
    "change_operating_mode_in_settings_devices_services_vehicle_climate_scheduler": "Ändra driftläge under Inställningar → Enheter och tjänster → Vehicle Climate Scheduler.",
    "changes_affect_scheduling_these_actions_do_not_stop_an_ongoing_climate_session": "Ändringarna påverkar schemat. Åtgärderna stoppar inte en pågående klimatsession.",
    "changes_saved": "Ändringarna har sparats.",
    "check_date_time_temperature_and_duration_before_duplicating": "Kontrollera datum, tid, temperatur och varaktighet före duplicering.",
    "checked_holiday_rule_applies_unchecked_ordinary_day": "Markerad = helgdagsregeln gäller. Avmarkerad = vanlig dag.",
    "choices_apply_permanently_including_future_years_year_only_changes_displayed_dates": "Valen gäller permanent, även kommande år. Året ändrar bara vilka datum som visas.",
    "choose_a_return_time_after_outbound_or_select_next_day": "Välj en returtid efter utresan eller välj nästa dag.",
    "choose_valid_date_time_duration_and_weekdays": "Välj giltigt datum, tid, varaktighet och veckodagar.",
    "climate_action_returned_vehicle_unconfirmed": "Klimatkommando returnerat – bilens status obekräftad",
    "climate_continuity_changed_manual_control_retained": "Klimatsessionens kontinuitet ändrades; manuell styrning kvarstår",
    "climate_reported_active": "Klimatisering rapporterad aktiv",
    "climate_reported_off": "Klimatisering rapporterad avstängd",
    "climate_start_is_too_soon": "Klimatstarten ligger för nära i tiden.",
    "climate_start_must_be_at_least_60_seconds_in_the_future": "Klimatstart måste vara minst 60 sekunder framåt i tiden.",
    "climate_start_prefix": "Klimatstart: ",
    "close": "Stäng",
    "completed_simulated": "Slutförd (simulerad)",
    "copy": " (kopia)",
    "could_not_undo_cancellation_prefix": "Det gick inte att återaktivera avresan: ",
    "delete_activity": "Ta bort aktivitet?",
    "delete_activity_2": "Ta bort aktivitet",
    "delete_both_departures": "Ta bort båda avresorna",
    "delete_entire_series": "Ta bort hela serien",
    "deletion_cannot_be_undone_history_is_retained_and_deletion_does_not_stop_an_ongoing_climate_session": "Borttagningen kan inte ångras. Historiken bevaras och en pågående klimatsession stoppas inte.",
    "departure": "Avresa",
    "departure_is_in_the_past": "Avresan har passerat.",
    "departure_prefix": "Avresa: ",
    "departures": "Avresor",
    "difference_prefix": "Skillnad: ",
    "disable_both_departures": "Inaktivera båda avresorna",
    "disable_departure": "Inaktivera avresan",
    "disable_series": "Inaktivera serien",
    "disabled": "Inaktiverad",
    "disabled_2": " · Inaktiverad",
    "dismiss_message": "Stäng meddelande",
    "duplicate_activity": "Duplicera aktivitet",
    "duration_is_not_allowed_in_this_operating_mode": "Varaktigheten är inte tillåten i detta driftläge.",
    "each_departure_can_be_changed_before_its_scheduled_climate_start_the_date_refers_to_the_outbound_trip_even_for_next_day_returns": "Varje avresa kan ändras före sin planerade klimatstart. Datumet avser utresan, även vid retur nästa dag.",
    "edit": "Redigera",
    "edit_activity": "Redigera aktivitet",
    "edit_activity_prefix": "Redigera aktivitet: ",
    "enable_both_departures": "Aktivera båda avresorna",
    "enable_departure": "Aktivera avresan",
    "enable_series": "Aktivera serien",
    "enabled": "Aktiverad",
    "end_date_cannot_precede_start_date": "Slutdatum får inte föregå startdatum.",
    "end_date_optional_inclusive": "Slutdatum (valfritt, inklusive)",
    "end_pause": "Avsluta paus",
    "error": "Fel",
    "external_weather_lookup_not_authorized_for_this_vehicle": "Extern väderhämtning är inte godkänd för denna bil",
    "first_departure_prefix": "Första avresa: ",
    "first_departure_return_prefix": "Första avresa (retur): ",
    "fixed_temperature_source": "Fast temperaturkälla",
    "forecast_not_measured_cabin_temperature": "Prognos, inte uppmätt kupétemperatur",
    "forecast_outdoor_temperature_prefix": "Prognostiserad utetemperatur: ",
    "frontend_and_integration_versions_differ_refresh_the_browser_frontend_prefix": "Olika versioner av frontend och integration. Uppdatera webbläsaren. Frontend: ",
    "gps_position_unavailable": "GPS-position saknas",
    "ha_action_returned_vehicle_unconfirmed": "HA-åtgärd returnerad – bilens status obekräftad",
    "ha_reports_active_climate_mode_physical_verification_required": "HA rapporterar aktivt klimatläge – fysisk kontroll krävs",
    "ha_zone_temperature_source": "Temperaturkälla för HA-zon",
    "hide_inactive_departures": "Dölj inaktiva avresor",
    "history": "Historik",
    "holiday": "Helgdag",
    "holiday_ascension_day": "Kristi himmelsfärdsdag",
    "holiday_boxing_day": "Annandag jul",
    "holiday_christmas_day": "Juldagen",
    "holiday_constitution_day": "Norges nationaldag",
    "holiday_easter_monday": "Annandag påsk",
    "holiday_easter_sunday": "Påskdagen",
    "holiday_good_friday": "Långfredagen",
    "holiday_labour_day": "Första maj",
    "holiday_maundy_thursday": "Skärtorsdagen",
    "holiday_new_years_day": "Nyårsdagen",
    "holiday_rule_saved": "Helgdagsregeln har sparats.",
    "holiday_whit_monday": "Annandag pingst",
    "holiday_whit_sunday": "Pingstdagen",
    "holidays": "Helgdagar",
    "integration_prefix": "Integration: ",
    "invalid_gps_position": "Ogiltig GPS-position",
    "invalid_temperature_mode": "Ogiltigt temperaturläge",
    "invalid_temperature_or_unit": "Ogiltig temperatur eller enhet",
    "invalid_temperature_policy": "Ogiltig temperaturregel",
    "invalid_temperature_source": "Ogiltig temperaturkälla",
    "invalid_zone_mapping": "Ogiltig zonkoppling",
    "loading": "Läser in…",
    "location_report_is_stale": "Positionsuppgifterna är för gamla",
    "manage_activities": "Hantera aktiviteter",
    "manage_activity": "Hantera aktivitet",
    "manage_activity_prefix": "Hantera aktivitet: ",
    "manage_departure_prefix": "Hantera avresa: ",
    "met_forecast_at_vehicle_location": "MET – prognos för bilens position",
    "minutes_before_departure": "Minuter före avresa",
    "minutes_remaining": "minuter återstår",
    "multiple_mapped_zones_overlap": "Flera tilldelade zoner överlappar",
    "name_optional": "Namn (valfritt)",
    "new_activity": "Ny aktivitet",
    "next_day": " nästa dag",
    "next_day_2": "Nästa dag",
    "no_climate_events_recorded": "Inga klimathändelser registrerade",
    "no_eligible_future_occurrences": "Inga giltiga framtida förekomster.",
    "no_further_scheduled_starts": "Inga fler planerade starter",
    "no_planned_departures": "Inga planerade avresor",
    "no_scheduled_departures": "Inga schemalagda avresor",
    "no_temperature_restriction_calendar_controls": "Ingen temperaturbegränsning – kalendern styr",
    "no_temperature_source_mapped_to_vehicle_zone": "Ingen temperaturkälla kopplad till bilens zon",
    "no_valid_forecast_at_climate_start": "Ingen giltig prognos vid klimatstart",
    "no_valid_occurrence_on_this_date_or_scheduled_climate_start_has_passed": "Ingen giltig förekomst detta datum eller planerad klimatstart har passerat.",
    "occurrence_cancelled": "Förekomsten {date} har ställts in.",
    "occurrence_cannot_be_changed_after_scheduled_climate_start": "Förekomsten kan inte ändras efter planerad klimatstart.",
    "occurrence_date": "Datum för förekomst",
    "occurrence_restored": "Den inställda avresan för {date} har återaktiverats.",
    "once": "En gång",
    "other_vehicle_profiles_are_unaffected": "Andra bilprofiler påverkas inte.",
    "outbound": "Utresa",
    "outbound_date": "Datum för utresa",
    "overrides_the_temperature_policy_only_never_safety_restrictions": "Åsidosätter endast temperaturregeln, aldrig säkerhetsspärrarna.",
    "pause_ended": "Pausen har avslutats.",
    "pause_series": "Pausa serien",
    "pause_series_through": "Pausa serien till och med",
    "pause_through_prefix": "Paus till och med ",
    "paused": "Pausad",
    "paused_through_prefix": "Pausad till och med ",
    "pending": "Väntar",
    "physical_adapter_unsupported": "Fysisk adapter stöds inte",
    "physical_scheduling_blocked_or_unconfirmed": "Fysisk schemastyrning blockerad eller obekräftad",
    "physical_scheduling_inhibited_native_safety_control": "Fysisk schemastyrning spärrad – inbyggd säkerhetsspärr",
    "physical_scheduling_ready": "Fysisk schemastyrning klar",
    "physical_scheduling_sends_real_commands_when_enabled_in_vehicle_settings_simulation_and_adapter_preview_send_no_commands": "Fysisk schemastyrning skickar verkliga kommandon när den aktiverats i Bilinställningar. Simulering och adaptertest skickar inga kommandon.",
    "planned_departure": "Planerad avresa",
    "planned_start_prefix": "Planerad start: ",
    "precondition_regardless_of_temperature_policy": "Klimatisera oberoende av temperaturregeln",
    "preconditioning_duration_must_be_within_the_allowed_range": "Klimatiseringens varaktighet måste ligga inom tillåtet intervall.",
    "recorded_prefix": "Registrerad: ",
    "refresh": "Uppdatera",
    "removing_the_return_leaves_the_cancelled_outbound_disabled_enable_it_separately_if_needed": "Om returresan tas bort förblir den inställda utresan inaktiverad. Aktivera den separat vid behov.",
    "repeat_weekly": "Upprepa varje vecka",
    "reported_climate_mode_prefix": "Rapporterat klimatläge: ",
    "reported_outdoor_temperature_prefix": "Rapporterad utetemperatur: ",
    "restart_check_vehicle_manually": "Omstart – kontrollera bilen manuellt",
    "restore_both_departures": "Återaktivera båda avresorna",
    "restore_outbound": "Återaktivera utresan",
    "restore_return": "Återaktivera returresan",
    "return": "Returresa",
    "return_day": "Returdag",
    "return_departure": "Avresa för returresan",
    "return_must_be_after_the_outbound_departure": "Returen måste avgå efter utresan.",
    "return_prefix": "Retur: ",
    "return_time_is_not_valid_on_the_selected_date": "Returtiden är inte giltig på valt datum.",
    "returned": "Returnerat",
    "round_trip": "Tur och retur",
    "safety_guard_or_authorization_changed_manual_control_retained": "Säkerhetsspärr eller behörighet ändrades; manuell styrning kvarstår",
    "same_day": "Samma dag",
    "save": "Spara",
    "scheduled_departures_check_dispatch_mode_in_settings_devices_services_vehicle_climate_scheduler": "Planerade avresor · Kontrollera driftläge i Inställningar → Enheter och tjänster → Vehicle Climate Scheduler",
    "select_a_date_in_the_series_vcs_validates_the_date_and_climate_start_when_saving": "Välj ett datum i serien. VCS kontrollerar datum och klimatstart när du sparar.",
    "select_a_start_date": "Välj startdatum.",
    "select_at_least_one_weekday": "Välj minst en veckodag.",
    "select_departure_time": "Välj avresetid.",
    "selected_holidays": "Valda helgdagar",
    "series_paused_through": "Serien är pausad till och med {date}.",
    "settings_are_hidden_until_the_connection_is_restored": "Inställningar döljs tills anslutningen återupprättats.",
    "show_dates_for": "Visa datum för",
    "show_fewer_departures": "Visa färre avresor",
    "show_inactive_departures": "Visa inaktiva avresor",
    "show_more_departures": "Visa fler avresor",
    "simulated_climate_running": "Simulerad klimatisering pågår",
    "simulated_start": "Simulerad start",
    "simulation_off": "Simulering av",
    "skip_holidays": "Hoppa över helgdagar",
    "skipped_before_arming": "Utelämnad – före aktivering",
    "skipped_departure_expired": "Utelämnad – avresan har passerat",
    "skipped_duration_outside_10_30_minutes": "Utelämnad – varaktighet utanför 10–30 minuter",
    "skipped_overlapping_activity": "Utelämnad – överlappande aktivitet",
    "skipped_safety_condition_or_duration": "Utelämnad – säkerhetsvillkor eller varaktighet",
    "skipped_safety_guard": "Utelämnad – säkerhetsspärr",
    "skipped_start_window_missed": "Utelämnad – startfönstret har passerat",
    "skipped_temperature_policy": "Utelämnad – temperaturregel",
    "start_confirmed_prefix": "Start bekräftad: ",
    "start_date": "Startdatum",
    "start_recorded_awaiting_confirmation": "Start registrerad – väntar på bekräftelse",
    "start_returned_but_session_continuity_not_confirmed_manual_check_required": "Start returnerad men sessionens kontinuitet inte bekräftad; manuell kontroll krävs",
    "step_prefix": "steg ",
    "stop_attempt_recorded": "Stoppförsök registrerat",
    "stop_confirmed_prefix": "Stopp bekräftat: ",
    "stop_requested_prefix": "Stoppkommando: ",
    "stop_window_missed_manual_control_retained": "Stoppfönstret har passerat; manuell styrning kvarstår",
    "suggest_earliest_departure": "Föreslå tidigaste avresa",
    "target_prefix": "Mål: ",
    "temperature_basis_prefix": "Temperaturunderlag: ",
    "temperature_c": "Temperatur °C",
    "temperature_difference_exceeds_tolerance": "Temperaturskillnaden överstiger toleransen",
    "temperature_must_be_prefix": "Temperaturen måste vara ",
    "temperature_policy_overridden": "Temperaturregeln åsidosatt",
    "temperature_report_is_stale": "Temperaturuppgifterna är för gamla",
    "temperature_source_unavailable": "Temperaturkällan är otillgänglig",
    "temperature_source_unavailable_2": "Temperaturkällan är otillgänglig",
    "the_activity_remains_disabled": "Aktiviteten förblir inaktiverad.",
    "the_entire_series_and_all_planned_occurrences_will_be_deleted": "Hela serien och alla planerade förekomster tas bort.",
    "the_planned_departure_will_be_deleted": "Den planerade avresan tas bort.",
    "this_date_is_cancelled": "Detta datum är inställt.",
    "timeout": "Tidsgräns överskriden",
    "tolerance_prefix": "Tolerans: ",
    "uncertain_result_no_retry": "Osäkert resultat – inget nytt försök",
    "uncertain_stop_no_retry": "Osäkert stopp – inget nytt försök",
    "undo": "Ångra",
    "undo_cancellation": "Återaktivera avresa",
    "unknown": "okänd",
    "vehicle_location_unavailable": "Bilens position är otillgänglig",
    "vehicle_tracker_cannot_be_uniquely_identified": "Bilens spårningsenhet kan inte identifieras entydigt",
    "waiting_for_climate_start": "Väntar på klimatstart",
    "waiting_for_integration_retrying_automatically": "Väntar på integrationen. Försöker igen automatiskt…",
    "weather_cache_capacity_reached": "Vädercachens kapacitetsgräns uppnådd",
    "weather_forecast_is_stale": "Väderprognosen är för gammal",
    "weekday_1": "Mån",
    "weekday_2": "Tis",
    "weekday_3": "Ons",
    "weekday_4": "Tor",
    "weekday_5": "Fre",
    "weekday_6": "Lör",
    "weekday_7": "Sön",
    "weekly": "Varje vecka",
    "within_temperature_tolerance": "Inom temperaturtoleransen"
  }
};
// END GENERATED VCS MESSAGES
function displayLocale(hass){
  const language=hass?.locale?.language||hass?.language;
  if(typeof language!=="string"||!language.trim())return undefined;
  try{return Intl.getCanonicalLocales(language.trim().replaceAll("_","-"))[0];}catch{return undefined;}
}
function translationLanguage(hass){
  const primary=(displayLocale(hass)||"en").split("-")[0].toLowerCase();
  const language=["no","nn"].includes(primary)?"nb":primary;
  return Object.hasOwn(VCS_MESSAGES,language)?language:"en";
}
function translator(hass){
  const catalog=VCS_MESSAGES[translationLanguage(hass)];
  return (key,params={})=>{
    const message=Object.hasOwn(catalog,key)?catalog[key]:Object.hasOwn(VCS_MESSAGES.en,key)?VCS_MESSAGES.en[key]:key;
    return message.replace(/\{([a-zA-Z0-9_]+)\}/g,(placeholder,name)=>Object.hasOwn(params,name)?String(params[name]):placeholder);
  };
}
function holidayLabel(t,id){
  const key="holiday_"+id;
  const label=t(key);
  return label===key?String(id).replaceAll("_"," "):label;
}
function dateDisplay(hass,date,zone){
  const mode=hass?.locale?.date_format;
  const language=mode==="system"?undefined:displayLocale(hass);
  const options={timeZone:zone,year:"numeric",month:"numeric",day:"numeric"};
  const formatter=new Intl.DateTimeFormat(language,options);
  if(mode==="custom"){
    const pattern=hass?.locale?.date_format_custom;
    const parts=typeof pattern==="string"?pattern.match(/YYYY|YY|MM|M|DD|D|[-/. ]/g):null;
    const fields={YYYY:["year","numeric"],YY:["year","2-digit"],MM:["month","2-digit"],M:["month","numeric"],DD:["day","2-digit"],D:["day","numeric"]};
    if(parts&&parts.join("")===pattern){
      const tokens=parts.filter(part=>fields[part]).map(part=>fields[part][0]);
      if(tokens.length===3&&new Set(tokens).size===3)return parts.map(part=>{
        if(!fields[part])return part;
        const [field,width]=fields[part];
        return new Intl.DateTimeFormat(language,{timeZone:zone,[field]:width}).formatToParts(date).find(item=>item.type===field)?.value||"";
      }).join("");
    }
  }
  if(["DMY","MDY","YMD"].includes(mode)){
    const parts=formatter.formatToParts(date);
    const values=Object.fromEntries(parts.map(part=>[part.type,part.value]));
    const separator=parts.find(part=>part.type==="literal")?.value||"/";
    const names={D:"day",M:"month",Y:"year"};
    return [...mode].map(key=>values[names[key]]).join(separator);
  }
  return formatter.format(date);
}
function dateOnly(hass,day){if(!day)return "";return dateDisplay(hass,new Date(day+"T12:00:00Z"),"UTC");}
function dateTime(hass,iso,zone){
  if(!iso)return "";
  const date=new Date(iso);
  const mode=hass?.locale?.time_format;
  const language=displayLocale(hass);
  const twelve=mode==="12"||(mode!=="24"&&new Intl.DateTimeFormat(mode==="system"?undefined:language,{hour:"numeric"}).resolvedOptions().hour12);
  const time=new Intl.DateTimeFormat(language,{timeZone:zone,hour:twelve?"numeric":"2-digit",minute:"2-digit",hourCycle:twelve?"h12":"h23"}).format(date);
  return dateDisplay(hass,date,zone)+" · "+time;
}
function overviewRows(rows,expanded){
  if(expanded)return rows;
  const seen=new Set();
  return rows.filter(row=>{const key=JSON.stringify([row.uid||row.summary,row.leg||"outbound"]);if(seen.has(key))return false;seen.add(key);return true;});
}
class VehicleClimateSchedulerCard extends HTMLElement {
  setConfig(config){this.config=config;this.year=new Date().getFullYear();this.tab="overview";this.expandedProfiles=new Set();this.expandedInactive=new Set();this.expandedHistory=new Set();if(!this.shadowRoot)this.attachShadow({mode:"open"});this.render();}
  connectedCallback(){this.scheduleRefresh(0);}
  disconnectedCallback(){clearTimeout(this.refreshTimer);clearTimeout(this.undoTimer);this.undoNotice=null;this.refreshTimer=null;this.connectionGeneration=(this.connectionGeneration||0)+1;}
  set hass(value){
    const first=!this._hass;
    const localeChanged=!first&&JSON.stringify([this._hass.language,this._hass.locale])!==JSON.stringify([value.language,value.locale]);
    this._hass=value;
    if(first&&this.isConnected)this.scheduleRefresh(0);
    if(localeChanged&&this.isConnected){
      if(this.editor||this.profileEditing||this.busy||this.shadowRoot?.querySelector("dialog[open]"))this.pendingRender=true;
      else this.render();
    }
  }
  getCardSize(){return 5;}
  scheduleRefresh(delay=15000){
    clearTimeout(this.refreshTimer);
    if(this.isConnected)this.refreshTimer=setTimeout(()=>this.refresh(),delay);
  }
  async refresh(force=false){
    if(!this.isConnected||!this._hass){this.scheduleRefresh(2000);return;}
    if(this.refreshing||(!force&&(this.busy||this.editor||this.profileEditing||this.shadowRoot?.querySelector("dialog[open]")))){this.scheduleRefresh(2000);return;}
    this.refreshing=true;
    const generation=this.connectionGeneration||0, year=this.year;
    try{
      let timeout;
      let data;
      try { data=await Promise.race([this._hass.callWS({type:D+"/snapshot",year}),new Promise((_,reject)=>{timeout=setTimeout(()=>reject(new Error("Snapshot timeout")),10000);})]); } finally { clearTimeout(timeout); }
      if(!this.isConnected||generation!==(this.connectionGeneration||0)||year!==this.year)return;
      const changed=JSON.stringify(data)!==JSON.stringify(this.data)||!!this.error||!!this.waiting||!!this.pendingRender;
      this.data=data;this.error="";this.waiting=false;this.failures=0;
      if(changed){if(!this.editor&&!this.profileEditing&&!this.shadowRoot.querySelector("dialog[open]")){this.pendingRender=false;this.render();}else this.pendingRender=true;}
    }catch(e){
      if(!this.isConnected||generation!==(this.connectionGeneration||0))return;
      this.failures=(this.failures||0)+1;
      this.waiting=true;this.error=e.message||String(e);
      if(!this.editor&&!this.profileEditing&&!this.shadowRoot.querySelector("dialog[open]"))this.render();
    }finally{
      this.refreshing=false;
      this.scheduleRefresh(this.waiting?Math.min(30000,2000*Math.pow(2,Math.min(this.failures||0,4)-1)):15000);
    }
  }
  async write(payload, explain=null){
    if(this.busy||this.waiting)return;
    this.busy=true;this.error="";
    try{
      await this._hass.callWS(payload);
      const t=translator(this._hass);
      const message=payload.type===D+"/save_departure"?(payload.uid?t("changes_saved"):t("activity_created")):payload.type===D+"/delete_departure"?t("activity_deleted"):payload.type===D+"/holiday"?t("holiday_rule_saved"):t("changes_saved");
      this.clearUndo();this.notify(message);
      this.editor=null;this.profileEditing=false;this.pendingRender=true;this.render();
      await this.refresh(true);
    }catch(e){this.error=explain?explain(e):(e.message||String(e));this.renderError();}
    finally{this.busy=false;this.scheduleRefresh(1000);}
  }
  confirmDelete(activity,profile,t){
    if(this.busy||this.waiting)return;
    const dialog=document.createElement("dialog");
    const add=(tag,text,parent=dialog)=>{const e=document.createElement(tag);e.textContent=text;parent.append(e);return e;};
    dialog.setAttribute("aria-labelledby","vcs-delete-title");
    const title=add("h3",t("delete_activity"));title.id="vcs-delete-title";
    add("strong",activity.summary);add("p",profile.name);
    add("p",activity.weekdays?.length?t("the_entire_series_and_all_planned_occurrences_will_be_deleted"):activity.return_time?t("both_outbound_and_return_departures_will_be_deleted"):t("the_planned_departure_will_be_deleted"));
    add("p",t("deletion_cannot_be_undone_history_is_retained_and_deletion_does_not_stop_an_ongoing_climate_session"));
    add("p",t("other_vehicle_profiles_are_unaffected"));
    const actions=add("div","");actions.className="actions";
    const cancel=add("button",t("cancel"),actions);cancel.autofocus=true;cancel.onclick=()=>dialog.close();
    const confirm=add("button",activity.weekdays?.length?t("delete_entire_series"):activity.return_time?t("delete_both_departures"):t("delete_activity_2"),actions);confirm.className="destructive";confirm.onclick=()=>{dialog.close();this.write({type:D+"/delete_departure",vehicle_id:profile.vehicle_id,uid:activity.uid});};
    dialog.addEventListener("close",()=>dialog.remove(),{once:true});
    this.shadowRoot.append(dialog);dialog.showModal();cancel.focus();
  }
  activityDialog(activity,profile,t,occurrence=null){
    if(this.busy||this.waiting||this.shadowRoot.querySelector("dialog[open]"))return;
    const dialog=document.createElement("dialog");
    const add=(tag,text,parent=dialog)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=text;parent.append(e);return e;};
    const title=add("h3",t("manage_activity"));title.id="vcs-control-title";
    dialog.setAttribute("aria-labelledby",title.id);
    add("strong",activity.summary);add("p",profile.name).className="muted";
    const format=(iso)=>dateTime(this._hass,iso,profile.timezone);
    if(occurrence)add("p",format(occurrence.departure));
    const todayParts=Object.fromEntries(new Intl.DateTimeFormat("en-CA",{timeZone:profile.timezone,year:"numeric",month:"2-digit",day:"2-digit",calendar:"gregory",numberingSystem:"latn"}).formatToParts(new Date()).map(part=>[part.type,part.value]));
    const today=todayParts.year+"-"+todayParts.month+"-"+todayParts.day;
    const paused=activity.paused_until&&activity.paused_until>=today;
    const paired=!!activity.return_time;
    const err=add("p","");err.className="error";err.setAttribute("role","alert");
    const group=add("div");group.className="control-options";
    const execute=async(action,day="",leg="both")=>{
      if(this.busy||this.waiting)return;
      this.busy=true;err.textContent="";
      const controls=[...dialog.querySelectorAll("button,input,select")];
      const previous=controls.map(c=>c.disabled);
      controls.forEach(c=>c.disabled=true);
      try{
        await this._hass.callWS({type:D+"/control_activity",vehicle_id:profile.vehicle_id,uid:activity.uid,action,day,...(paired?{leg}:{})});
        dialog.close();this.pendingRender=true;
        this.notify(this.controlMessage(action,day,activity,t,leg));
        this.clearUndo();
        if(action==="cancel")this.offerUndo(profile,activity,day,t,leg);
        await this.refresh(true);
      }catch(e){
        err.textContent=({occurrence_already_started_or_invalid:t("no_valid_occurrence_on_this_date_or_scheduled_climate_start_has_passed"),start_too_early:t("climate_start_is_too_soon"),departure_in_past:t("departure_is_in_the_past")}[e.message]||e.message||String(e));
      }finally{this.busy=false;controls.forEach((c,i)=>c.disabled=previous[i]);if(this.undoNotice&&!dialog.open)this.render();this.scheduleRefresh(1000);}
    };
    const actionButton=(label,fn,parent=group)=>{const b=add("button",label,parent);b.onclick=fn;return b;};
    if(paired){
      const upcoming=(profile.management_departures||[]).filter(row=>row.uid===activity.uid&&row.recurrence_id);
      const recurring=!!activity.weekdays?.length;
      const anchorParts=Object.fromEntries(new Intl.DateTimeFormat("en-CA",{timeZone:profile.timezone,year:"numeric",month:"2-digit",day:"2-digit",calendar:"gregory",numberingSystem:"latn"}).formatToParts(new Date(activity.start)).map(part=>[part.type,part.value]));
      const firstDate=anchorParts.year+"-"+anchorParts.month+"-"+anchorParts.day;
      const yesterday=new Date(Date.parse(today+"T12:00:00Z")-86400000).toISOString().slice(0,10);
      const label=add("label",t("outbound_date"),group);label.className="field";
      const selected=add("input",undefined,label);selected.type="date";selected.min=activity.return_day_offset===1?yesterday:today;selected.required=true;
      selected.value=occurrence?.recurrence_id||upcoming.find(row=>row.editable)?.recurrence_id||(recurring?"":firstDate);
      if(!recurring)selected.readOnly=true;
      const hint=add("small","",group);hint.className="muted";
      const fields={
        outbound:[t("cancel_outbound"),t("restore_outbound")],
        return:[t("cancel_return"),t("restore_return")],
        both:[t("cancel_both_departures"),t("restore_both_departures")]
      };
      const isCancelled=(leg)=>((activity.cancelled_dates||[]).includes(selected.value)||(activity["cancelled_"+leg+"_dates"]||[]).includes(selected.value));
      const buttons={};
      for(const leg of ["outbound","return","both"]){
        buttons[leg]=actionButton("",()=>{
          if(!selected.reportValidity())return;
          const restore=leg==="both"?isCancelled("outbound")&&isCancelled("return"):isCancelled(leg);
          execute(restore?"restore":"cancel",selected.value,leg);
        });
      }
      const sync=()=>{
        const day=selected.value;
        const weekday=day?((new Date(day+"T12:00:00Z").getUTCDay()+6)%7)+1:0;
        const valid=!!day&&day>=selected.min&&day>=firstDate&&(recurring?activity.weekdays.includes(weekday)&&(!activity.end_date||day<=activity.end_date):day===firstDate);
        const known=upcoming.filter(row=>row.recurrence_id===day);
        const editable=leg=>{const row=known.find(item=>item.leg===leg);return row?row.editable!==false:!(day<=today&&known.length);};
        const outbound=isCancelled("outbound"),back=isCancelled("return");
        for(const leg of ["outbound","return"]){
          const cancelled=isCancelled(leg),button=buttons[leg];
          button.textContent=fields[leg][cancelled?1:0];button.className=cancelled?"primary":"danger";
          button.disabled=!valid||!editable(leg);
        }
        // Avoid an ambiguous undo that would restore a leg that was already cancelled.
        buttons.both.hidden=outbound!==back;
        buttons.both.textContent=fields.both[outbound&&back?1:0];
        buttons.both.className=outbound&&back?"primary":"danger";
        buttons.both.disabled=!valid||!editable("outbound")||!editable("return");
        hint.textContent=t("each_departure_can_be_changed_before_its_scheduled_climate_start_the_date_refers_to_the_outbound_trip_even_for_next_day_returns");
      };
      selected.oninput=sync;selected.onchange=sync;sync();
    }else if(activity.weekdays?.length){
      const upcoming=(profile.management_departures||[]).filter(row=>row.uid===activity.uid&&row.recurrence_id);
      const label=add("label",t("occurrence_date"),group);label.className="field";
      const selected=add("input",undefined,label);selected.type="date";selected.min=today;selected.required=true;
      selected.value=occurrence?.recurrence_id||upcoming.find(row=>row.editable)?.recurrence_id||"";
      const hint=add("small","",group);hint.className="muted";
      const b=actionButton("",()=>{if(selected.reportValidity())execute((activity.cancelled_dates||[]).includes(selected.value)?"restore":"cancel",selected.value);});
      const sync=()=>{
        const cancelled=(activity.cancelled_dates||[]).includes(selected.value);
        const known=upcoming.find(row=>row.recurrence_id===selected.value);
        const weekday=selected.value?((new Date(selected.value+"T12:00:00Z").getUTCDay()+6)%7)+1:0;
        const valid=selected.value&&selected.value>=today&&activity.weekdays.includes(weekday)&&(!activity.end_date||selected.value<=activity.end_date);
        b.className=cancelled?"primary":"danger";b.textContent=cancelled?t("undo_cancellation"):t("cancel_this_occurrence");
        b.disabled=!valid||!!(known&&!known.editable);
        hint.textContent=known&&!known.editable?t("occurrence_cannot_be_changed_after_scheduled_climate_start"):cancelled?t("this_date_is_cancelled"):t("select_a_date_in_the_series_vcs_validates_the_date_and_climate_start_when_saving");
      };
      selected.oninput=sync;selected.onchange=sync;sync();
    }
    if(activity.weekdays?.length){
      if(paused){
        add("p",t("paused_through_prefix")+dateOnly(this._hass,activity.paused_until),group).className="muted";
        actionButton(t("end_pause"),()=>execute("resume"));
      }else{
        const label=add("label",t("pause_series_through"),group);label.className="field";
        const day=add("input",undefined,label);day.type="date";day.min=today;day.value=today;day.required=true;
        actionButton(t("pause_series"),()=>{if(day.reportValidity())execute("pause",day.value);}).className="primary";
      }
    }
    const recurring=!!activity.weekdays?.length;
    const enabled=activity.enabled!==false;
    actionButton(enabled?(recurring?t("disable_series"):paired?t("disable_both_departures"):t("disable_departure")):(recurring?t("enable_series"):paired?t("enable_both_departures"):t("enable_departure")),()=>execute(enabled?"disable":"enable")).className=enabled?"danger":"primary";
    add("small",t("changes_affect_scheduling_these_actions_do_not_stop_an_ongoing_climate_session"),group).className="muted";
    const deleteLabel=recurring?t("delete_entire_series"):paired?t("delete_both_departures"):t("delete_activity_2");
    actionButton(deleteLabel,()=>{if(this.busy||this.waiting)return;dialog.close();this.confirmDelete(activity,profile,t);}).className="danger";
    const footer=add("div");footer.className="actions";
    const close=actionButton(t("close"),()=>dialog.close(),footer);close.autofocus=true;
    dialog.addEventListener("cancel",e=>{if(this.busy)e.preventDefault();});
    dialog.addEventListener("close",()=>dialog.remove(),{once:true});
    this.shadowRoot.append(dialog);dialog.showModal();close.focus();
  }
  clearUndo(){
    clearTimeout(this.undoTimer);this.undoNotice=null;
    this.shadowRoot?.querySelector(".undo-notice")?.remove();
  }
  offerUndo(profile,activity,day,t,leg="both"){
    this.undoNotice={profileId:profile.vehicle_id,uid:activity.uid,day,leg,paired:!!activity.return_time,message:this.controlMessage("cancel",day,activity,t,leg)};
    this.undoTimer=setTimeout(()=>this.clearUndo(),12000);
  }
  async undoCancellation(notice,t){
    if(this.busy||this.waiting||this.undoNotice!==notice)return;
    this.busy=true;this.clearUndo();
    try{
      await this._hass.callWS({type:D+"/control_activity",vehicle_id:notice.profileId,uid:notice.uid,action:"restore",day:notice.day,...(notice.paired?{leg:notice.leg}:{})});
      this.notify(t("occurrence_restored",{date:dateOnly(this._hass,notice.day)}));
      this.pendingRender=true;await this.refresh(true);
    }catch(e){this.notify(t("could_not_undo_cancellation_prefix")+(e.message||String(e)));}
    finally{this.busy=false;this.scheduleRefresh(1000);}
  }
  notify(message){
    // HA owns the toast outside the card's shadow root and rerender lifecycle.
    this.dispatchEvent(new CustomEvent("hass-notification",{detail:{message},bubbles:true,composed:true}));
  }
  controlMessage(action,day,activity,t,leg="both"){
    const date=dateOnly(this._hass,day);
    const messages={
      cancel:t("occurrence_cancelled",{date}),
      restore:t("occurrence_restored",{date}),
      pause:t("series_paused_through",{date}),
      resume:t("pause_ended"),
      disable:t("activity_disabled"),
      enable:t("activity_enabled")
    };
    const scope=activity.return_time&&["cancel","restore"].includes(action)?(leg==="outbound"?t("outbound"):leg==="return"?t("return"):t("both_departures"))+" · ":"";
    return activity.summary+": "+scope+messages[action];
  }
  renderError(){const n=this.shadowRoot.querySelector(".error");if(n)n.textContent=this.error||"";}
  render(){
    const root=this.shadowRoot;if(!root)return;root.replaceChildren();
    const el=(tag,text,parent)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(parent)parent.append(n);return n;};
    const t=translator(this._hass);
    const button=(label,parent,fn,cls="")=>{const b=el("button",label,parent);b.className=cls;b.onclick=fn;return b;};
    const style=el("style",`:host{display:block}ha-card{display:block;box-sizing:border-box;width:100%;min-width:0;padding:16px;container-type:inline-size} [hidden]{display:none!important}.roundtrip-fields{grid-column:1/-1;display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:12px}.roundtrip-fields input,.roundtrip-fields select{min-width:0;width:100%}.activity-controls{display:flex;align-items:center;gap:4px;flex-shrink:0;flex-wrap:nowrap}.activity-controls button,.departure .activity-controls .menu{height:44px;min-height:44px;min-width:44px;box-sizing:border-box;display:inline-flex;align-items:center;justify-content:center}.inactive-toggle{display:block;margin-top:12px;min-height:44px;color:var(--secondary-text-color)}.inactive-group{border:1px solid var(--divider-color);border-radius:12px;padding:0 10px;margin-top:8px}.inactive-group .departure:last-child{border-bottom:0}.undo-notice{display:flex;align-items:center;flex-wrap:wrap;gap:8px;padding:10px;margin:8px 0;border:1px solid var(--divider-color);border-radius:12px;background:var(--secondary-background-color,var(--card-background-color))}.undo-notice span{flex:1;min-width:100px;overflow-wrap:anywhere}.undo-notice button{min-height:44px}.departure.history-row{display:block;overflow-wrap:anywhere}.history-row summary{cursor:pointer;min-height:44px;padding:8px 0}.history-row summary strong{display:block}.history-details{padding:4px 0 8px}.edit-icon{display:none;--mdc-icon-size:20px}.edit-action{display:inline-flex;align-items:center;justify-content:center}@container (max-width:420px){.edit-label{display:none}.edit-icon{display:inline-block}.activity-controls{gap:2px}.departure{gap:8px}}h2{font-size:19px;margin:0 0 12px}h3{font-size:16px;margin:12px 0}p{margin:8px 0}.tabs,.toolbar,.actions{display:flex;gap:8px;flex-wrap:wrap;align-items:center}.tabs{border-bottom:1px solid var(--divider-color);padding-bottom:10px}.tabs button.selected,.primary{background:var(--primary-color);color:var(--text-primary-color,#fff);border-color:transparent}button,input,select{font:inherit;color:var(--primary-text-color);background:var(--card-background-color);border:1px solid var(--divider-color);padding:8px;border-radius:8px;box-sizing:border-box}button{cursor:pointer}button:disabled{opacity:.5;cursor:default}section{margin:14px 0}.muted{color:var(--secondary-text-color);font-size:13px}.departure{display:flex;justify-content:space-between;gap:12px;padding:10px 0;border-bottom:1px solid var(--divider-color)}.next{font-size:24px;font-weight:600}.scroll{overflow:auto}table{border-collapse:collapse;width:100%}th,td{padding:8px;border-bottom:1px solid var(--divider-color);text-align:left}td:not(:first-child),th:not(:first-child){text-align:center}input[type=checkbox]{width:18px;height:18px;accent-color:var(--primary-color)}.fields{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:12px}label.field{display:flex;flex-direction:column;gap:5px}label.check{display:inline-flex;align-items:center;gap:6px;margin:5px 10px 5px 0}.error{color:var(--error-color);white-space:pre-wrap}.panel{border:1px solid var(--divider-color);border-radius:12px;padding:12px;margin:12px 0}.actions{margin-top:12px}.danger{color:var(--error-color)}dialog{width:min(420px,calc(100vw - 48px));box-sizing:border-box;border:1px solid var(--divider-color);border-radius:18px;padding:24px;background:var(--card-background-color);color:var(--primary-text-color);box-shadow:0 12px 40px #0006}dialog{max-height:calc(100dvh - 32px);overflow:auto}.control-options{display:flex;flex-direction:column;gap:8px}.control-options button{text-align:center;min-height:44px;border-radius:999px;font-weight:500;padding:10px 16px;color:var(--primary-color);border:1px solid var(--primary-color)}.control-options button.primary{color:var(--text-primary-color,#fff);border-color:transparent}.control-options button.danger{color:var(--error-color);border-color:var(--error-color)}.control-options input{width:100%;min-width:0}.departure>div:first-child{min-width:0;overflow-wrap:anywhere}.departure .menu{align-self:center;min-width:40px;min-height:40px;flex-shrink:0}.suppressed{text-decoration:line-through;color:var(--secondary-text-color)}dialog::backdrop{background:#0009}dialog .actions{justify-content:flex-end}.destructive{background:var(--error-color,#b91c1c);color:white;border-color:transparent}`,root);
    const card=el("ha-card",undefined,root);el("h2","Vehicle Climate Scheduler",card);
    el("div","VCS "+VERSION,card).className="muted";
    const tabs=el("div",undefined,card);tabs.className="tabs";
    for(const [key,name] of [["overview",t("departures")],["activities",t("activities")],["holidays",t("holidays")],["simulation",t("history")]])button(name,tabs,()=>{this.tab=key;this.profileEditing=false;this.editor=null;this.render();},this.tab===key?"selected":"");
    button("↻",tabs,()=>this.refresh(true)).setAttribute("aria-label",t("refresh"));
    el("p",this.waiting?t("waiting_for_integration_retrying_automatically"):this.error||"",card).className=this.waiting?"muted":"error"; if(this.waiting&&this.failures>=4)el("p",this.error,card).className="muted";
    if(!this.data){el("p",t("loading"),card);return;} if(this.waiting){el("p",t("settings_are_hidden_until_the_connection_is_restored"),card);return;}
    if(this.data.version!==VERSION){
      el("p",t("frontend_and_integration_versions_differ_refresh_the_browser_frontend_prefix")+VERSION+" · "+t("integration_prefix")+(this.data.version||t("unknown")),card).className="error";
      return;
    }
    if(["manual","duplicate","error"].includes(this.data.frontend_status))el("p",t("automatic_resource_registration_requires_attention_in_ha_status_prefix")+this.data.frontend_status,card).className="muted";
    if(this.undoNotice){
      const notice=this.undoNotice;
      const banner=el("div",undefined,card);banner.className="undo-notice";banner.setAttribute("role","status");
      el("span",notice.message,banner);
      const undo=button(t("undo"),banner,()=>this.undoCancellation(notice,t),"primary");undo.disabled=!!(this.busy||this.waiting);
      button("×",banner,()=>this.clearUndo()).setAttribute("aria-label",t("dismiss_message"));
    }
    const profiles=this.data.profiles;
    const format=(iso,p)=>dateTime(this._hass,iso,p.timezone);
    if(this.tab==="overview"){
      el("p",t("scheduled_departures_check_dispatch_mode_in_settings_devices_services_vehicle_climate_scheduler"),card).className="muted";
      for(const p of profiles){const sec=el("section",undefined,card);el("h3",p.name,sec);
        const all=p.management_departures||p.next_departures;
        const expanded=this.expandedProfiles.has(p.vehicle_id);
        const active=all.filter(o=>(o.status||"scheduled")==="scheduled");
        const inactive=all.filter(o=>(o.status||"scheduled")!=="scheduled");
        const rows=overviewRows(active,expanded);
        if(!rows.length)el("p",t("no_planned_departures"),sec).className="muted";
        let first=true;
        const renderDeparture=(o,parent)=>{
          const row=el("div",undefined,parent);row.className="departure";
          const left=el("div",undefined,row);
          const status=o.status||"scheduled";
          const suppressed=status!=="scheduled";
          el("div",format(o.departure,p),left).className=suppressed?"suppressed":first?"next":"";
          if(!suppressed)first=false;
          el("div",o.summary,left);
          const statusLabel={cancelled:t("cancelled"),disabled:t("disabled"),paused:t("paused")}[status];
          if(statusLabel)el("div",statusLabel,left).className="muted";
          const activity=p.events.find(e=>e.uid===o.uid);
          if(activity){const menu=button("⋮",row,()=>this.activityDialog(activity,p,t,o),"menu");menu.setAttribute("aria-label",t("manage_departure_prefix")+o.summary);}
        };
        for(const o of rows)renderDeparture(o,sec);
        const actions=el("div",undefined,sec);actions.className="actions";
        if(active.length>overviewRows(active,false).length)button(expanded?t("show_fewer_departures"):t("show_more_departures"),actions,()=>{if(expanded)this.expandedProfiles.delete(p.vehicle_id);else this.expandedProfiles.add(p.vehicle_id);this.render();}).setAttribute("aria-expanded",String(expanded));
        button(t("manage_activities"),actions,()=>{this.vehicle=p.vehicle_id;this.tab="activities";this.render();});
        if(inactive.length){
          const open=this.expandedInactive.has(p.vehicle_id);
          const toggle=button((open?t("hide_inactive_departures"):t("show_inactive_departures"))+" ("+inactive.length+")",sec,()=>{if(open)this.expandedInactive.delete(p.vehicle_id);else this.expandedInactive.add(p.vehicle_id);this.render();},"inactive-toggle");
          toggle.setAttribute("aria-expanded",String(open));
          if(open){const group=el("div",undefined,sec);group.className="inactive-group";for(const o of inactive)renderDeparture(o,group);}
        }
      }return;
    }
    if(this.tab==="simulation"){
      el("p",t("physical_scheduling_sends_real_commands_when_enabled_in_vehicle_settings_simulation_and_adapter_preview_send_no_commands"),card).className="muted";
      for(const p of profiles){
        const sec=el("section",undefined,card);sec.className="panel";el("h3",p.name,sec);
        const enabled=!!p.simulation_enabled;
        const state=p.simulation_state||{status:"disabled"};
        const statusLabels={disabled:t("simulation_off"),idle:t("no_scheduled_departures"),waiting:t("waiting_for_climate_start"),running:t("simulated_climate_running"),completed:t("no_further_scheduled_starts")};
        const status=el("strong",p.mode==="live"?(p.safety_inhibited===true?t("physical_scheduling_inhibited_native_safety_control"):p.start_permitted!==true?t("physical_scheduling_blocked_or_unconfirmed"):t("physical_scheduling_ready")):p.mode==="preview"?t("adapter_preview_active"):(statusLabels[state.status]||state.status),sec);
        if(state.status==="running")status.style.color="var(--success-color,#219653)";
        if(state.summary){el("p",state.summary+" · "+state.temperature+" °C",sec);el("div",t("climate_start_prefix")+format(state.planned_start,p),sec);el("div",t("departure_prefix")+format(state.departure,p),sec);}
        if(state.status==="running"){el("p",state.remaining_minutes+" "+t("minutes_remaining"),sec);const progress=el("progress",undefined,sec);progress.max=state.minutes;progress.value=Math.max(0,state.minutes-state.remaining_minutes);progress.style.width="100%";}
        el("p",p.mode==="preview"?t("adapter_preview_active_no_commands_sent"):t("change_operating_mode_in_settings_devices_services_vehicle_climate_scheduler"),sec).className="muted";
        if(!(p.simulation_log||[]).length)el("p",t("no_climate_events_recorded"),sec).className="muted";
        for(const log of p.simulation_log||[]){const row=el("details",undefined,sec);row.className="departure history-row";const historyKey=JSON.stringify([p.vehicle_id,log.uid,log.planned_start,log.recorded_at]);row.open=this.expandedHistory.has(historyKey);row.ontoggle=()=>{if(!row.isConnected)return;if(row.open)this.expandedHistory.add(historyKey);else this.expandedHistory.delete(historyKey);};const summary=el("summary",undefined,row);el("strong",log.summary,summary);el("div",format(log.planned_start,p)+" · "+log.temperature+" °C · "+log.minutes+" min",summary).className="muted";const info=el("div",undefined,row);info.className="history-details";el("div",t("planned_start_prefix")+format(log.planned_start,p),info);el("div",t("recorded_prefix")+format(log.recorded_at,p),info);const skipped=log.status==="skipped_conflict";const dispatchLabels={live_running:t("climate_reported_active"),live_stop_pending:t("stop_attempt_recorded"),stop_reported_off:t("climate_reported_off"),already_off:t("already_off"),live_already_off:t("already_off"),live_released:t("automatic_stop_relinquished_check_vehicle"),live_recovery_manual:t("restart_check_vehicle_manually"),live_stop_uncertain:t("uncertain_stop_no_retry"),live_skipped_guard:log.error_code?t("skipped_safety_guard"):t("skipped_safety_condition_or_duration"),live_skipped_ambient:t("skipped_temperature_policy"),live_skipped_duration:t("skipped_duration_outside_10_30_minutes"),live_skipped_window:t("skipped_start_window_missed"),climate_reported_active:t("ha_reports_active_climate_mode_physical_verification_required"),adapter_preview:t("adapter_preview_passed_no_command_sent"),preview_failed:t("adapter_preview_failed"),climate_returned:t("climate_action_returned_vehicle_unconfirmed"),dispatch_pending:log.live_run?t("start_recorded_awaiting_confirmation"):t("attempt_saved_result_unknown"),script_returned:t("ha_action_returned_vehicle_unconfirmed"),dispatch_uncertain:t("uncertain_result_no_retry"),skipped_before_arming:t("skipped_before_arming"),skipped_expired:t("skipped_departure_expired")};const status=el("strong",dispatchLabels[log.status]|| (skipped?t("skipped_overlapping_activity"):new Date(log.departure)<=new Date()?t("completed_simulated"):t("simulated_start")),summary);for(const [key,label] of [["start_confirmed_at",t("start_confirmed_prefix")],["stop_requested_at",t("stop_requested_prefix")],["stop_confirmed_at",t("stop_confirmed_prefix")]])if(log[key])el("div",label+format(log[key],p),info);if(log.ambient_reason){const reasonLabels={ambient_disabled:t("no_temperature_restriction_calendar_controls"),ambient_needed:t("temperature_difference_exceeds_tolerance"),ambient_within_tolerance:t("within_temperature_tolerance"),ambient_override:t("temperature_policy_overridden"),ambient_unavailable:t("temperature_source_unavailable"),ambient_invalid_policy:t("invalid_temperature_policy")};el("div",reasonLabels[log.ambient_reason]||log.ambient_reason,info);const modes={fixed:t("fixed_temperature_source"),zone:t("ha_zone_temperature_source"),met:t("met_forecast_at_vehicle_location")};if(modes[log.ambient_source_mode])el("div",t("temperature_basis_prefix")+modes[log.ambient_source_mode],info).className="muted";const sourceLabels={forecast_estimate:t("forecast_not_measured_cabin_temperature"),forecast_stale:t("weather_forecast_is_stale"),forecast_unavailable:t("no_valid_forecast_at_climate_start"),forecast_not_authorized:t("external_weather_lookup_not_authorized_for_this_vehicle"),forecast_cache_full:t("weather_cache_capacity_reached"),ambient_stale:t("temperature_report_is_stale"),ambient_zone_unmapped:t("no_temperature_source_mapped_to_vehicle_zone"),ambient_zone_ambiguous:t("multiple_mapped_zones_overlap"),location_tracker_unresolved:t("vehicle_tracker_cannot_be_uniquely_identified"),location_unavailable:t("vehicle_location_unavailable"),location_stale:t("location_report_is_stale"),location_not_gps:t("gps_position_unavailable"),location_invalid_coordinates:t("invalid_gps_position"),ambient_invalid_temperature:t("invalid_temperature_or_unit"),ambient_invalid_source:t("invalid_temperature_source"),ambient_unavailable:t("temperature_source_unavailable_2"),ambient_invalid_mapping:t("invalid_zone_mapping"),ambient_invalid_mode:t("invalid_temperature_mode")};if(sourceLabels[log.ambient_source_reason])el("div",sourceLabels[log.ambient_source_reason],info).className="muted";if(Number.isFinite(log.ambient_celsius))el("div",(log.ambient_source_mode==="met"?t("forecast_outdoor_temperature_prefix"):t("reported_outdoor_temperature_prefix"))+log.ambient_celsius.toFixed(1)+" °C · "+t("target_prefix")+log.temperature+" °C"+(Number.isFinite(log.ambient_tolerance_celsius)?" · "+t("tolerance_prefix")+log.ambient_tolerance_celsius+" °C":"")+(Number.isFinite(log.ambient_difference_celsius)?" · "+t("difference_prefix")+log.ambient_difference_celsius.toFixed(1)+" °C":""),info).className="muted";}if(log.reported_state)el("div",t("reported_climate_mode_prefix")+log.reported_state,info);for(const step of log.command_steps||[])el("div",step.action+" · "+({returned:t("returned"),timeout:t("timeout"),error:t("error"),pending:t("pending")}[step.status]||step.status)+" · "+(step.elapsed_seconds??"?")+" s",info).className="muted";if(log.error){const reasons={"Safety guard or authorization changed; manual control retained":t("safety_guard_or_authorization_changed_manual_control_retained"),"Climate continuity changed; manual control retained":t("climate_continuity_changed_manual_control_retained"),"Stop window missed; manual control retained":t("stop_window_missed_manual_control_retained"),"Start returned but session continuity not confirmed; manual check required":t("start_returned_but_session_continuity_not_confirmed_manual_check_required")};el("div",reasons[log.error]||log.error,info);}for(const action of log.action_plan||[])el("div",action.action+" → "+action.data.entity_id+" · "+(action.data.temperature??action.data.hvac_mode),info).className="muted";if(skipped)status.style.color="var(--warning-color,#e59b27)";}
      }return;
    }
    if(this.tab==="holidays"){
      el("p",t("choices_apply_permanently_including_future_years_year_only_changes_displayed_dates"),card).className="muted";
      const bar=el("div",undefined,card);bar.className="toolbar";el("span",t("show_dates_for"),bar);
      const year=el("input",undefined,bar);year.type="number";year.min=1900;year.max=2200;year.value=this.year;year.onchange=()=>{this.year=Number(year.value);this.refresh(true);};
      const scroll=el("div",undefined,card);scroll.className="scroll";const table=el("table",undefined,scroll),head=el("tr",undefined,table);el("th",t("holiday"),head);
      for(const p of profiles)el("th",p.name,head);
      for(const h of this.data.holidays){const row=el("tr",undefined,table);el("td",holidayLabel(t,h.id)+" · "+dateOnly(this._hass,h.date),row);
        for(const p of profiles){const cell=el("td",undefined,row),i=el("input",undefined,cell);i.type="checkbox";i.checked=!p.ignored_holidays.includes(h.id);i.setAttribute("aria-label",p.name+" "+h.id);i.onchange=()=>{const active=i.checked;i.checked=!active;this.write({type:D+"/holiday",vehicle_id:p.vehicle_id,holiday_id:h.id,active});};}}
      el("p",t("checked_holiday_rule_applies_unchecked_ordinary_day"),card).className="muted";return;
    }
    const select=el("select",undefined,card);for(const p of profiles){const o=el("option",p.name,select);o.value=p.vehicle_id;}select.value=profiles.some(p=>p.vehicle_id===this.vehicle)?this.vehicle:(profiles[0]?.vehicle_id||"");this.vehicle=select.value;select.onchange=()=>{this.vehicle=select.value;this.editor=null;this.render();};
    const p=profiles.find(p=>p.vehicle_id===this.vehicle);if(!p)return;
    if(!this.editor){button(t("add_new_activity"),card,async()=>{if(this.busy)return;this.busy=true;try{const defaults=await this._hass.callWS({type:D+"/planning_defaults",vehicle_id:p.vehicle_id});if(this.vehicle!==p.vehicle_id||this.tab!=="activities")return;this.editor={start:defaults.departure,minutes:defaults.minutes,automatic:true};this.error="";this.render();}catch(err){this.error=err.message||String(err);this.renderError();}finally{this.busy=false;}},"primary");
      for(const e of p.events){const row=el("div",undefined,card);row.className="departure";const info=el("div",undefined,row);el("strong",e.summary,info);if(e.return_time)el("div",t("round_trip")+" · "+e.return_time.slice(0,5)+(e.return_day_offset===1?t("next_day"):""),info).className="muted";el("div",format(e.start,p)+" · "+(e.weekdays?.length?t("weekly"):t("once"))+" · "+(e.temperature??21)+" °C / "+(e.minutes??30)+" min"+(e.enabled===false?t("disabled_2"):""),info).className="muted";const controls=el("div",undefined,row);controls.className="activity-controls";const edit=button("",controls,()=>{this.editor=e;this.render();},"edit-action");edit.setAttribute("aria-label",t("edit_activity_prefix")+e.summary);edit.title=t("edit");el("span",t("edit"),edit).className="edit-label";const editIcon=el("ha-icon",undefined,edit);editIcon.setAttribute("icon","mdi:pencil");editIcon.className="edit-icon";editIcon.setAttribute("aria-hidden","true");const menu=button("⋮",controls,()=>this.activityDialog(e,p,t),"menu");menu.setAttribute("aria-label",t("manage_activity_prefix")+e.summary);if(e.paused_until)el("div",t("pause_through_prefix")+dateOnly(this._hass,e.paused_until),info).className="muted";
      }return;}
    const e=this.editor, panel=el("section",undefined,card);panel.className="panel";el("h3",e.uid?t("edit_activity"):t("new_activity"),panel);
    const fields=el("div",undefined,panel);fields.className="fields";
    const field=(name,type,value,parent=fields)=>{const l=el("label",name,parent);l.className="field";const i=el("input",undefined,l);i.type=type;i.value=value??"";return i;};
    const localParts=(value)=>Object.fromEntries(new Intl.DateTimeFormat("en-CA",{timeZone:p.timezone,year:"numeric",month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit",hourCycle:"h23",calendar:"gregory",numberingSystem:"latn"}).formatToParts(new Date(value)).map(x=>[x.type,x.value]));
    const parts=localParts(e.start||new Date());
    const name=field(t("name_optional"),"text",e.summary||"");name.placeholder=t("planned_departure");
    const date=field(t("start_date"),"date",e.draft_date??(parts.year+"-"+parts.month+"-"+parts.day));
    const time=field(t("departure"),"time",e.draft_time??(e.start?parts.hour+":"+parts.minute:""));
    const returnLabel=el("label",undefined,fields);returnLabel.className="check";
    const addReturn=el("input",undefined,returnLabel);addReturn.type="checkbox";addReturn.checked=!!e.return_time;
    el("span",t("add_return"),returnLabel);
    const returnFields=el("div",undefined,fields);returnFields.className="roundtrip-fields";
    const returnTime=field(t("return_departure"),"time",(e.return_time||"").slice(0,5),returnFields);
    const returnDayLabel=el("label",t("return_day"),returnFields);returnDayLabel.className="field";
    const returnDay=el("select",undefined,returnDayLabel);
    for(const [value,label] of [["0",t("same_day")],["1",t("next_day_2")]]){const option=el("option",label,returnDay);option.value=value;}
    returnDay.value=String(e.return_day_offset??0);
    const shared=el("small",t("both_departures_share_the_same_settings_holiday_rules_follow_the_outbound_date"),returnFields);shared.className="muted";shared.style.gridColumn="1/-1";
    const returnVisibility=()=>{returnFields.hidden=!addReturn.checked;returnTime.required=addReturn.checked;returnTime.disabled=!addReturn.checked;returnDay.disabled=!addReturn.checked;};
    returnVisibility();
    const invalidReturn=()=>addReturn.checked&&(!returnTime.value||(!Number(returnDay.value)&&returnTime.value<=time.value));
    const returnPayload=()=>({return_time:addReturn.checked?returnTime.value:"",return_day_offset:addReturn.checked?Number(returnDay.value):0});
    const limits=p.temperature_limits||{min:16,max:30,step:.5};
    const defaultTemp=limits.min+Math.max(0,Math.min(Math.round((limits.max-limits.min)/limits.step),Math.round((21-limits.min)/limits.step)))*limits.step;
    const temp=field(t("temperature_c"),"number",e.temperature??p.default_temperature??Number(defaultTemp.toFixed(6)));temp.min=limits.min;temp.max=limits.max;temp.step=limits.step;temp.required=true;el("small",t("allowed_prefix")+limits.min+"–"+limits.max+" °C · "+limits.step,temp.parentElement).className="muted";
    const minutes=field(t("minutes_before_departure"),"number",e.minutes??p.default_minutes??30);const durationLimits=p.duration_limits;minutes.min=durationLimits?.min??1;minutes.max=durationLimits?.max??120;minutes.step=1;minutes.required=true;el("small",durationLimits?t("allowed_prefix")+minutes.min+"–"+minutes.max+" min":t("physical_adapter_unsupported"),minutes.parentElement).className="muted";
    const check=(label,parent,value)=>{const l=el("label",undefined,parent);l.className="check";const i=el("input",undefined,l);i.type="checkbox";i.checked=value;el("span",label,l);return i;};
    const enabled=check(t("enabled"),panel,e.enabled!==false);
    if(e.return_time&&!e.weekdays?.length){
      const anchor=parts.year+"-"+parts.month+"-"+parts.day;
      if((e.cancelled_dates||[]).includes(anchor)||(e.cancelled_outbound_dates||[]).includes(anchor)){
        const removalWarning=el("small",t("removing_the_return_leaves_the_cancelled_outbound_disabled_enable_it_separately_if_needed"),panel);
        removalWarning.className="muted";
        const syncRemovalWarning=()=>{removalWarning.hidden=addReturn.checked;};
        addReturn.addEventListener("change",syncRemovalWarning);syncRemovalWarning();
      }
    }
    const repeat=check(t("repeat_weekly"),panel,!!e.weekdays?.length);
    const rec=el("div",undefined,panel),days=[];for(const [i,n] of (["weekday_1","weekday_2","weekday_3","weekday_4","weekday_5","weekday_6","weekday_7"].map(key=>t(key))).entries())days.push(check(n,rec,(e.weekdays||[]).includes(i+1)));
    const endLabel=el("label",t("end_date_optional_inclusive"),rec);endLabel.className="field";const end=el("input",undefined,endLabel);end.type="date";end.value=e.end_date||"";
    const ambientOverride=check(t("precondition_regardless_of_temperature_policy"),panel,e.ambient_override===true);
    el("small",t("overrides_the_temperature_policy_only_never_safety_restrictions"),panel).className="muted";
    const policy=el("select",undefined,rec);for(const [v,n] of [["skip_all",t("skip_holidays")],["include_all",t("all_days")],["skip_except_selected",t("selected_holidays")]]){const o=el("option",n,policy);o.value=v;}policy.value=e.holiday_policy||"skip_all";
    const exceptions=el("div",undefined,rec),allowed=[];for(const h of this.data.holidays)allowed.push([h.id,check(holidayLabel(t,h.id),exceptions,(e.allowed_holidays||[]).includes(h.id))]);
    const visibility=()=>{rec.hidden=!repeat.checked;exceptions.hidden=policy.value!=="skip_except_selected";};visibility();
    let automatic=!!e.automatic, generation=0, defaultPending=0, previewPending=false, saveButton;
    const syncSave=()=>{if(saveButton)saveButton.disabled=!!(defaultPending||previewPending);};
    const preview=el("p","",panel);preview.className="muted";preview.style.whiteSpace="pre-line";
    const explain=err=>({invalid_planning_duration:t("duration_is_not_allowed_in_this_operating_mode"),departure_in_past:t("departure_is_in_the_past"),start_too_early:t("climate_start_must_be_at_least_60_seconds_in_the_future"),no_future_occurrence:t("no_eligible_future_occurrences"),invalid_return_departure:t("return_time_is_not_valid_on_the_selected_date"),"Return must depart after outbound in local time":t("return_must_be_after_the_outbound_departure")}[err.message]||err.message||String(err));
    const payload=()=>({vehicle_id:p.vehicle_id,uid:e.uid||"",start_date:date.value,departure_time:time.value,weekdays:repeat.checked?days.flatMap((d,i)=>d.checked?[i+1]:[]):[],end_date:repeat.checked?end.value:"",minutes:Number(minutes.value),holiday_policy:repeat.checked?policy.value:"skip_all",allowed_holidays:repeat.checked?allowed.filter(x=>x[1].checked).map(x=>x[0]):[],...returnPayload()});
    const updatePreview=async()=>{const token=++generation;if(!panel.isConnected)return;previewPending=true;syncSave();try{if(!date.value||!time.value||!minutes.checkValidity()||invalidReturn()||(repeat.checked&&!payload().weekdays.length)){preview.textContent=invalidReturn()?t("choose_a_return_time_after_outbound_or_select_next_day"):t("choose_valid_date_time_duration_and_weekdays");return;}const result=await this._hass.callWS({type:D+"/planning_preview",...payload()});if(token!==generation||!panel.isConnected)return;if(!result){preview.textContent=t("the_activity_remains_disabled");return;}preview.textContent=(result.first_leg==="return"?t("first_departure_return_prefix"):t("first_departure_prefix"))+format(result.departure,p)+" · "+t("climate_start_prefix")+format(result.planned_start,p)+(result.return_departure?"\n"+t("return_prefix")+format(result.return_departure,p)+" · "+t("climate_start_prefix")+format(result.return_planned_start,p):"");}catch(err){if(token===generation&&panel.isConnected)preview.textContent=explain(err);}finally{if(token===generation){previewPending=false;syncSave();}}};
    const suggest=async()=>{if(!minutes.checkValidity())return;const token=++generation;defaultPending++;syncSave();try{const result=await this._hass.callWS({type:D+"/planning_defaults",vehicle_id:p.vehicle_id,minutes:Number(minutes.value)});if(token!==generation||!automatic||!panel.isConnected)return;date.value=result.start_date;time.value=result.departure_time;await updatePreview();}catch(err){if(token===generation&&panel.isConnected)preview.textContent=explain(err);}finally{defaultPending--;if(token===generation)previewPending=false;syncSave();}};
    date.oninput=time.oninput=()=>{automatic=false;updatePreview();};
    addReturn.onchange=()=>{returnVisibility();updatePreview();};
    returnTime.oninput=updatePreview;returnTime.onchange=updatePreview;returnDay.onchange=updatePreview;
    minutes.onchange=()=>{if(automatic&&!repeat.checked)suggest();else updatePreview();};
    repeat.onchange=()=>{automatic=false;if(repeat.checked&&!days.some(d=>d.checked)&&date.value){const weekday=new Date(date.value+"T12:00:00Z").getUTCDay();days[(weekday+6)%7].checked=true;}visibility();updatePreview();};
    policy.onchange=()=>{visibility();updatePreview();};end.onchange=updatePreview;for(const d of days)d.onchange=updatePreview;for(const [,d] of allowed)d.onchange=updatePreview;
    button(t("suggest_earliest_departure"),panel,()=>{automatic=true;suggest();});
    queueMicrotask(updatePreview);
    const actions=el("div",undefined,panel);actions.className="actions";
    saveButton=button(t("save"),actions,()=>{const weekdays=repeat.checked?days.flatMap((d,i)=>d.checked?[i+1]:[]):[];if(defaultPending||previewPending)return;const invalid=[[date,!date.value,t("select_a_start_date")],[time,!time.value,t("select_departure_time")],[returnTime,invalidReturn(),t("choose_a_return_time_after_outbound_or_select_next_day")],[temp,!temp.checkValidity(),t("temperature_must_be_prefix")+limits.min+"–"+limits.max+" °C · "+t("step_prefix")+limits.step+" °C"],[minutes,!minutes.checkValidity(),t("preconditioning_duration_must_be_within_the_allowed_range")],[days[0],repeat.checked&&!weekdays.length,t("select_at_least_one_weekday")],[end,repeat.checked&&end.value&&end.value<date.value,t("end_date_cannot_precede_start_date")]];for(const [field,bad,message] of invalid){field.removeAttribute("aria-invalid");field.style.borderColor="";}const problem=invalid.find(x=>x[1]);if(problem){problem[0].setAttribute("aria-invalid","true");problem[0].style.borderColor="var(--error-color)";problem[0].focus();this.error=problem[2];this.renderError();return;}this.write({type:D+"/save_departure",vehicle_id:p.vehicle_id,uid:e.uid||"",summary:name.value.trim()||t("planned_departure"),start_date:date.value,departure_time:time.value,weekdays,end_date:repeat.checked?end.value:"",temperature:Number(temp.value),minutes:Number(minutes.value),enabled:enabled.checked,ambient_override:ambientOverride.checked,holiday_policy:repeat.checked?policy.value:"skip_all",allowed_holidays:repeat.checked?allowed.filter(x=>x[1].checked).map(x=>x[0]):[],...returnPayload()},explain);},"primary");syncSave();
    button(t("cancel"),actions,()=>{this.editor=null;this.render();});
    if(e.uid)button(t("duplicate_activity"),actions,()=>{
      if(this.busy||defaultPending||previewPending)return;
      if(!date.value||!time.value||!minutes.checkValidity()||!temp.checkValidity()||invalidReturn()){
        this.error=t("check_date_time_temperature_and_duration_before_duplicating");
        this.renderError();return;
      }
      // Preserve the selected wall-clock values directly, without a browser timezone conversion.
      const draft={summary:(name.value.trim()||t("planned_departure"))+t("copy"),
        start:e.start, draft_date:date.value,draft_time:time.value,
        temperature:Number(temp.value),minutes:Number(minutes.value),enabled:enabled.checked,ambient_override:ambientOverride.checked,
        weekdays:repeat.checked?days.flatMap((d,i)=>d.checked?[i+1]:[]):[],
        end_date:repeat.checked?end.value:"",
        holiday_policy:repeat.checked?policy.value:"skip_all",
        allowed_holidays:repeat.checked?allowed.filter(x=>x[1].checked).map(x=>x[0]):[],
        ...returnPayload(),automatic:false};
      // No original UID, creation metadata, cancellations or execution state.
      this.editor=draft;this.error="";this.render();
    });
    if(e.uid)button(t("delete_activity_2"),actions,()=>this.confirmDelete(e,p,t),"danger");
  }
}
if(!customElements.get("vehicle-climate-scheduler-card"))customElements.define("vehicle-climate-scheduler-card",VehicleClimateSchedulerCard);
window.customCards=window.customCards||[];window.customCards.push({type:"vehicle-climate-scheduler-card",name:"Vehicle Climate Scheduler",description:"Departures, activities and holiday administration"});
