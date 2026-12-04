# NIGHTCRAWLER — Navigationskarte

Erzeugt von `python tools/ncpatch.py map`. Nach jeder Änderung an
Routen, Slash-Commands oder Top-Level-Funktionen neu erzeugen.
Zahlen sind Zeilennummern für `ncpatch show` / `ncpatch sym`.

## Flask-Routen in bot.py (34)

```
 11598  GET              /                                                dashboard
 13116  GET              /api/abo/status                                  api_abo_status
 13097  DELETE           /api/annotations/<int:aid>                       api_annotation_delete
 12215  GET              /api/automation/status                           api_automation_status
 12237  POST             /api/automation/toggle                           api_automation_toggle
 22387  GET              /api/channel/categories                          api_channel_categories
 22393  POST             /api/channel/set                                 api_channel_set
 22240  GET              /api/channels/status                             api_channels_status
 21942  GET/DELETE       /api/clip/<fn>                                   api_clip_file
 21925  GET              /api/clips                                       api_clips
 21971  POST/DELETE      /api/clips/clear                                 api_clips_clear
 21871  GET              /api/debug/threads                               api_debug_threads
 13102  GET              /api/events                                      api_events
 12593  GET              /api/events/stream                               api_events_stream
 12452  GET              /api/health                                      api_health
 21902  POST             /api/highlights/config                           api_highlights_config
 11528  POST             /api/login                                       dashboard_login_submit
 13334  GET/POST         /api/notifications/quiet-hours                   api_quiet_hours
 12522  GET              /api/notify/status                               api_notify_status
 12533  POST             /api/notify/test                                 api_notify_test
 13170  GET              /api/proxy/heatmap                               api_proxy_heatmap
 13147  GET              /api/proxy/trend                                 api_proxy_trend
 21989  GET              /api/tts/<fn>                                    api_tts_file
 22814  GET              /api/upload_window                               api_upload_window
 12695  GET              /archive/<int:eid>/download                      archive_download
 12721  GET              /download/<int:recording_id>                     download
 12654  GET              /health                                          health
 21740  GET              /healthz                                         healthz
 11519  GET              /login                                           dashboard_login_page
 11553  GET              /logout                                          dashboard_logout
 11560  GET              /manifest.webmanifest                            pwa_manifest
 22795  GET              /overlay                                         overlay_page
 11584  GET              /pwa-icon-<variant>.png                          pwa_icon
 11570  GET              /sw.js                                           pwa_service_worker
```

## Flask-Routen in Blueprints, nc/routes/ (363)

```
   195  GET              /api/active-recordings                           api_active_recordings   [nc/routes/auskunft.py]
   422  GET              /api/activity-pulse                              api_activity_pulse   [nc/routes/auskunft.py]
   195  GET              /api/ai-log                                      api_ai_log   [nc/routes/stats.py]
   165  GET              /api/ai-log/<int:entry_id>                       api_ai_log_detail   [nc/routes/stats.py]
  1075  GET              /api/ai/anomalies                                api_ai_anomalies   [nc/routes/ai.py]
   777  POST             /api/ai/ask                                      api_ai_ask   [nc/routes/ai.py]
   942  POST             /api/ai/claude/save                              api_claude_save   [nc/routes/ai.py]
   922  GET              /api/ai/claude/status                            api_claude_status   [nc/routes/ai.py]
   960  POST             /api/ai/claude/test                              api_claude_test   [nc/routes/ai.py]
   880  GET              /api/ai/config                                   api_ai_config   [nc/routes/ai.py]
   388  GET              /api/ai/conversations                            api_ai_conversations_list   [nc/routes/ai.py]
   399  POST             /api/ai/conversations                            api_ai_conversations_create   [nc/routes/ai.py]
   409  GET              /api/ai/conversations/<int:conv_id>              api_ai_conversation_get   [nc/routes/ai.py]
   432  DELETE           /api/ai/conversations/<int:conv_id>              api_ai_conversation_delete   [nc/routes/ai.py]
   439  PATCH            /api/ai/conversations/<int:conv_id>              api_ai_conversation_patch   [nc/routes/ai.py]
   450  POST             /api/ai/conversations/<int:conv_id>/messages     api_ai_conversation_send   [nc/routes/ai.py]
   583  POST             /api/ai/conversations/<int:conv_id>/stream       api_ai_conversation_stream   [nc/routes/ai.py]
   681  POST             /api/ai/diagnose                                 api_ai_diagnose   [nc/routes/ai.py]
  1316  GET              /api/ai/forecast-storage                         api_ai_forecast_storage   [nc/routes/ai.py]
  1348  GET              /api/ai/health-score/<username>                  api_ai_health_score   [nc/routes/ai.py]
   373  GET              /api/ai/models                                   api_ai_models   [nc/routes/ai.py]
  1028  GET              /api/ai/predict-golive/<username>                api_ai_predict_golive   [nc/routes/ai.py]
  1004  POST             /api/ai/query                                    api_ai_query   [nc/routes/ai.py]
  1181  GET              /api/ai/recommendations                          api_ai_recommendations   [nc/routes/ai.py]
  1229  GET              /api/ai/report                                   api_ai_report   [nc/routes/ai.py]
  1283  GET              /api/ai/retry-advice/<username>                  api_ai_retry_advice   [nc/routes/ai.py]
  1139  GET              /api/ai/segments                                 api_ai_segments   [nc/routes/ai.py]
   979  GET              /api/ai/skills                                   api_ai_skills   [nc/routes/ai.py]
   548  GET              /api/archive                                     api_archive   [nc/routes/archive.py]
   827  DELETE           /api/archive/<int:eid>                           api_archive_delete   [nc/routes/archive.py]
   694  POST             /api/archive/<int:eid>/rename                    api_archive_rename   [nc/routes/archive.py]
   677  POST             /api/archive/bulk-delete                         api_archive_bulk_delete   [nc/routes/archive.py]
   669  GET              /api/archive/check                               api_archive_check   [nc/routes/archive.py]
   482  GET              /api/archive/duplicates                          api_archive_duplicates   [nc/routes/archive.py]
   498  POST             /api/archive/duplicates/delete                   api_archive_duplicates_delete   [nc/routes/archive.py]
   871  POST             /api/archive/index/<int:rid>                     api_archive_index_one   [nc/routes/archive.py]
   400  GET              /api/archive/scan                                api_archive_scan   [nc/routes/archive.py]
   431  POST             /api/archive/scan/adopt                          api_archive_scan_adopt   [nc/routes/archive.py]
   836  GET              /api/archive/search                              api_archive_search   [nc/routes/archive.py]
   856  GET              /api/archive/status                              api_archive_status   [nc/routes/archive.py]
   728  POST             /api/archive/upload                              api_archive_upload   [nc/routes/archive.py]
    50  GET/POST         /api/audio/config                                api_audio_config   [nc/routes/audio.py]
    87  POST             /api/audio/testtone                              api_audio_testtone   [nc/routes/audio.py]
   298  GET/POST         /api/auto-archive-rules                          api_archive_rules   [nc/routes/wartung.py]
   323  DELETE           /api/auto-archive-rules/<int:rule_id>            api_archive_rule_delete   [nc/routes/wartung.py]
   328  POST             /api/auto-archive-rules/run                      api_archive_rules_run   [nc/routes/wartung.py]
   164  GET              /api/azrael/agents                               api_azrael_agents   [nc/routes/azrael.py]
   100  POST             /api/azrael/ask                                  api_azrael_ask   [nc/routes/azrael.py]
   224  GET/POST         /api/azrael/context                              api_azrael_context   [nc/routes/azrael.py]
   121  GET              /api/azrael/core                                 api_azrael_core   [nc/routes/azrael.py]
   344  POST             /api/azrael/live_pause                           api_azrael_live_pause   [nc/routes/azrael.py]
   330  GET              /api/azrael/live_status                          api_azrael_live_status   [nc/routes/azrael.py]
   352  POST             /api/azrael/live_test                            api_azrael_live_test   [nc/routes/azrael.py]
   175  GET              /api/azrael/memories                             api_azrael_memories   [nc/routes/azrael.py]
   420  POST             /api/azrael/persona                              api_azrael_persona_set   [nc/routes/azrael.py]
   411  GET              /api/azrael/personas                             api_azrael_personas   [nc/routes/azrael.py]
   316  GET              /api/azrael/piper_status                         api_azrael_piper_status   [nc/routes/azrael.py]
   191  POST             /api/azrael/react                                api_azrael_react   [nc/routes/azrael.py]
   233  GET              /api/azrael/reaction                             api_azrael_reaction   [nc/routes/azrael.py]
   245  GET              /api/azrael/reactions                            api_azrael_reactions   [nc/routes/azrael.py]
   375  GET              /api/azrael/transcript                           api_azrael_transcript   [nc/routes/azrael.py]
   283  POST             /api/azrael/tts_test                             api_azrael_tts_test   [nc/routes/azrael.py]
   269  GET              /api/azrael/voices                               api_azrael_voices   [nc/routes/azrael.py]
   382  GET/POST         /api/azrael/whisper_model                        api_azrael_whisper_model   [nc/routes/azrael.py]
   344  GET              /api/backoff-watch                               api_backoff_watch   [nc/routes/beobachtung.py]
   290  POST             /api/backup/run                                  api_backup_run   [nc/routes/wartung.py]
   256  GET              /api/backup/status                               api_backup_status   [nc/routes/wartung.py]
   239  POST             /api/backup/system                               api_backup_system   [nc/routes/wartung.py]
   399  GET              /api/bandwidth/live                              api_bandwidth_live   [nc/routes/auskunft.py]
   533  GET              /api/beobachtung/dienste                         api_beobachtung_dienste   [nc/routes/beobachtung.py]
   526  GET              /api/beobachtung/lage                            api_beobachtung_lage   [nc/routes/beobachtung.py]
   548  POST             /api/beobachtung/steuern                         api_beobachtung_steuern   [nc/routes/beobachtung.py]
   376  GET              /api/bookmarks                                   api_bookmarks_list   [nc/routes/auskunft.py]
   198  GET              /api/brain                                       api_brain   [nc/routes/brain.py]
   131  GET              /api/brain/alarms                                api_brain_alarms   [nc/routes/brain.py]
   116  GET              /api/brain/creator                               api_brain_creator   [nc/routes/brain.py]
    93  GET              /api/brain/graph                                 api_brain_graph   [nc/routes/brain.py]
   158  GET              /api/brain/growth                                api_brain_growth   [nc/routes/brain.py]
    80  GET              /api/brain/health                                api_brain_health   [nc/routes/brain.py]
    82  POST             /api/chat/send                                   api_chat_send   [nc/routes/chat.py]
    54  GET              /api/chat/send_status                            api_chat_send_status   [nc/routes/chat.py]
   174  GET              /api/checks                                      api_checks   [nc/routes/auskunft.py]
    40  GET              /api/cohost                                      api_cohost   [nc/routes/cohost.py]
    52  POST             /api/cohost/config                               api_cohost_config   [nc/routes/cohost.py]
    53  GET/POST         /api/collections                                 api_collections   [nc/routes/collections.py]
    88  POST/DELETE      /api/collections/<int:cid>                       api_collection_modify   [nc/routes/collections.py]
   125  GET              /api/collections/<int:cid>/trackings             api_collection_trackings   [nc/routes/collections.py]
   443  GET              /api/community/stats                             api_community_stats   [nc/routes/auskunft.py]
   561  POST             /api/config/restore                              api_config_restore   [nc/routes/settings.py]
   533  GET              /api/config/snapshot                             api_config_snapshot   [nc/routes/settings.py]
   258  GET              /api/cookies/age                                 api_cookies_age   [nc/routes/settings.py]
   193  POST             /api/cookies/bereinigen                          api_cookies_bereinigen   [nc/routes/settings.py]
   138  POST             /api/cookies/fetch                               api_cookies_fetch   [nc/routes/settings.py]
    75  GET              /api/cookies/health                              api_cookies_health   [nc/routes/settings.py]
    82  POST             /api/cookies/update                              api_cookies_update   [nc/routes/settings.py]
   496  GET              /api/data/export                                 api_data_export   [nc/routes/auskunft.py]
   279  GET              /api/db/export                                   api_db_export   [nc/routes/settings.py]
   306  POST             /api/db/import                                   api_db_import   [nc/routes/settings.py]
   404  POST             /api/db/restore/apply                            api_db_restore_apply   [nc/routes/settings.py]
   343  GET              /api/db/restore/list                             api_db_restore_list   [nc/routes/settings.py]
   361  POST             /api/db/restore/prepare                          api_db_restore_prepare   [nc/routes/settings.py]
   266  GET              /api/db/summary                                  api_db_summary   [nc/routes/settings.py]
   164  GET              /api/defense/attacks                             api_defense_attacks   [nc/routes/abwehr.py]
   125  GET              /api/defense/crowdsec                            api_defense_crowdsec   [nc/routes/abwehr.py]
   146  GET              /api/defense/fail2ban                            api_defense_fail2ban   [nc/routes/abwehr.py]
    91  GET              /api/defense/overview                            api_defense_overview   [nc/routes/abwehr.py]
   245  POST             /api/discord/announce                            api_discord_announce   [nc/routes/discord.py]
   171  GET              /api/discord/clips_week                          api_discord_clips_week   [nc/routes/discord.py]
   189  GET              /api/discord/community                           api_discord_community   [nc/routes/discord.py]
   161  GET              /api/discord/invite                              api_discord_invite   [nc/routes/discord.py]
    64  GET              /api/discord/overview                            api_discord_overview   [nc/routes/discord.py]
   137  POST             /api/discord/webhook_test                        api_discord_webhook_test   [nc/routes/discord.py]
    86  POST             /api/donations/add                               api_donations_add   [nc/routes/money.py]
   132  GET              /api/donations/manual                            api_donations_manual   [nc/routes/money.py]
   146  POST             /api/donations/manual/<int:rid>/delete           api_donations_manual_delete   [nc/routes/money.py]
    60  POST             /api/donations/reset                             api_donations_reset   [nc/routes/money.py]
   161  GET              /api/donations/summary                           api_donations_summary   [nc/routes/money.py]
    56  GET              /api/einstellungen                               api_einstellungen   [nc/routes/einstellungen.py]
    68  POST             /api/einstellungen                               api_einstellungen_setzen   [nc/routes/einstellungen.py]
   102  POST             /api/einstellungen/uebernehmen                   api_einstellungen_uebernehmen   [nc/routes/einstellungen.py]
    86  POST             /api/einstellungen/zuruecksetzen                 api_einstellungen_zuruecksetzen   [nc/routes/einstellungen.py]
   193  GET              /api/evolution/changelog                         api_evolution_changelog   [nc/routes/evolution.py]
   178  GET              /api/evolution/history                           api_evolution_history   [nc/routes/evolution.py]
    89  GET              /api/evolution/learned                           api_evolution_learned   [nc/routes/evolution.py]
   111  GET              /api/evolution/proposals                         api_evolution_proposals   [nc/routes/evolution.py]
   132  POST             /api/evolution/proposals/<int:pid>/dismiss       api_evolution_dismiss   [nc/routes/evolution.py]
   149  POST             /api/evolution/proposals/bulk                    api_evolution_bulk   [nc/routes/evolution.py]
    79  POST             /api/evolution/run                               api_evolution_run   [nc/routes/evolution.py]
   208  GET              /api/evolution/snapshots                         api_evolution_snapshots   [nc/routes/evolution.py]
    43  GET              /api/evolution/status                            api_evolution_status   [nc/routes/evolution.py]
   229  GET              /api/finanzamt/entries                           api_finanzamt_entries   [nc/routes/money.py]
   249  POST             /api/finanzamt/entry                             api_finanzamt_add   [nc/routes/money.py]
   276  GET              /api/finanzamt/export.csv                        api_finanzamt_csv   [nc/routes/money.py]
   394  GET              /api/forecast/storage                            api_forecast_storage   [nc/routes/auskunft.py]
   297  GET              /api/freeai/status                               api_freeai_status   [nc/routes/auskunft.py]
    37  GET              /api/health-score                                api_health_score   [nc/routes/health.py]
   414  GET              /api/heatmap/lives/<username>                    api_heatmap_lives   [nc/routes/auskunft.py]
   409  GET              /api/heatmap/recordings                          api_heatmap_recordings   [nc/routes/auskunft.py]
   485  GET              /api/highlights                                  api_highlights   [nc/routes/auskunft.py]
    64  GET              /api/i18n/katalog                                api_i18n_katalog   [nc/routes/i18n.py]
    53  GET              /api/i18n/sprachen                               api_i18n_sprachen   [nc/routes/i18n.py]
   307  GET              /api/i18n/uebersetzer.js                         api_i18n_js   [nc/routes/i18n.py]
    77  POST             /api/i18n/waehlen                                api_i18n_waehlen   [nc/routes/i18n.py]
   161  GET              /api/insights/activity-clock                     api_insights_activity_clock   [nc/routes/insights.py]
    44  GET              /api/insights/best-times/<username>              api_insights_best_times   [nc/routes/insights.py]
   151  GET              /api/insights/catch-rate                         api_insights_catch_rate   [nc/routes/insights.py]
   126  GET              /api/insights/growth/<username>                  api_insights_growth   [nc/routes/insights.py]
   182  GET              /api/insights/leaderboard                        api_insights_leaderboard   [nc/routes/insights.py]
    77  GET              /api/insights/reliability                        api_insights_reliability   [nc/routes/insights.py]
   100  GET              /api/insights/session-stats                      api_insights_session_stats   [nc/routes/insights.py]
   216  GET              /api/insights/storage-by-streamer                api_insights_storage_by_streamer   [nc/routes/insights.py]
   848  GET              /api/ki/wahl                                     api_ki_wahl   [nc/routes/ai.py]
   857  POST             /api/ki/wahl                                     api_ki_wahl_setzen   [nc/routes/ai.py]
   225  GET              /api/kick/channel                                api_kick_channel   [nc/routes/kick.py]
   247  POST             /api/kick/channel                                api_kick_channel_set   [nc/routes/kick.py]
   103  GET              /api/kick/oauth/callback                         api_kick_oauth_callback   [nc/routes/kick.py]
   174  POST             /api/kick/oauth/disconnect                       api_kick_oauth_disconnect   [nc/routes/kick.py]
   152  POST             /api/kick/oauth/redirect                         api_kick_oauth_redirect   [nc/routes/kick.py]
    85  GET              /api/kick/oauth/start                            api_kick_oauth_start   [nc/routes/kick.py]
   131  GET              /api/kick/oauth/status                           api_kick_oauth_status   [nc/routes/kick.py]
   181  GET/POST         /api/kick/sendcheck                              api_kick_sendcheck   [nc/routes/kick.py]
   120  POST             /api/kickmod/config                              api_kickmod_config   [nc/routes/kickmod.py]
   168  POST             /api/kickmod/import_badwords                     api_kickmod_import_badwords   [nc/routes/kickmod.py]
   185  GET              /api/kickmod/learned                             api_kickmod_learned   [nc/routes/kickmod.py]
   216  POST             /api/kickmod/learned/clear                       api_kickmod_learned_clear   [nc/routes/kickmod.py]
   192  POST             /api/kickmod/learned/promote                     api_kickmod_learned_promote   [nc/routes/kickmod.py]
   252  POST             /api/kickmod/say                                 api_kickmod_say   [nc/routes/kickmod.py]
   222  POST             /api/kickmod/start                               api_kickmod_start   [nc/routes/kickmod.py]
    83  GET              /api/kickmod/status                              api_kickmod_status   [nc/routes/kickmod.py]
   236  POST             /api/kickmod/stop                                api_kickmod_stop   [nc/routes/kickmod.py]
    66  GET              /api/lagebild                                    api_lagebild   [nc/routes/lagebild.py]
   200  GET              /api/leitstand                                   api_leitstand   [nc/routes/leitstand.py]
   428  GET              /api/loyalty/leaderboard                         api_loyalty_leaderboard   [nc/routes/auskunft.py]
    79  POST             /api/marketing/config                            api_marketing_config   [nc/routes/marketing.py]
   111  GET              /api/marketing/preview                           api_marketing_preview   [nc/routes/marketing.py]
   121  POST             /api/marketing/send-now                          api_marketing_send_now   [nc/routes/marketing.py]
    53  GET              /api/marketing/status                            api_marketing_status   [nc/routes/marketing.py]
    71  POST             /api/marketing/toggle                            api_marketing_toggle   [nc/routes/marketing.py]
   146  GET              /api/mcp/export                                  api_mcp_export   [nc/routes/mcp.py]
    85  GET              /api/mcp/server                                  api_mcp_server_liste   [nc/routes/mcp.py]
   111  POST             /api/mcp/server                                  api_mcp_server_anlegen   [nc/routes/mcp.py]
   116  POST             /api/mcp/server/<sid>                            api_mcp_server_aendern   [nc/routes/mcp.py]
   121  DELETE           /api/mcp/server/<sid>                            api_mcp_server_loeschen   [nc/routes/mcp.py]
   132  POST             /api/mcp/server/<sid>/test                       api_mcp_server_test   [nc/routes/mcp.py]
   225  GET              /api/moderation/feed                             api_moderation_feed   [nc/routes/stats.py]
   101  POST             /api/news/config                                 api_news_config   [nc/routes/news.py]
    67  GET              /api/news/creators                               api_news_creators   [nc/routes/news.py]
    78  POST             /api/news/creators/generate                      api_news_creators_generate   [nc/routes/news.py]
   148  POST             /api/news/generate-now                           api_news_generate_now   [nc/routes/news.py]
   143  GET              /api/news/items                                  api_news_items   [nc/routes/news.py]
   134  GET              /api/news/preview                                api_news_preview   [nc/routes/news.py]
    54  GET              /api/news/status                                 api_news_status   [nc/routes/news.py]
    93  POST             /api/news/toggle                                 api_news_toggle   [nc/routes/news.py]
   258  GET              /api/ops/audit                                   api_ops_audit   [nc/routes/ops.py]
   325  GET              /api/ops/db-stats                                api_ops_db_stats   [nc/routes/ops.py]
   353  GET              /api/ops/disk-breakdown                          api_ops_disk_breakdown   [nc/routes/ops.py]
   204  GET              /api/ops/errors                                  api_ops_errors   [nc/routes/ops.py]
   271  GET              /api/ops/healthcheck                             api_ops_healthcheck   [nc/routes/ops.py]
   506  GET              /api/ops/log-tail                                api_ops_log_tail   [nc/routes/ops.py]
    81  GET              /api/ops/logtail                                 api_ops_logtail   [nc/routes/ops.py]
   169  GET              /api/ops/metrics                                 api_ops_metrics   [nc/routes/ops.py]
   152  GET              /api/ops/resource_history                        api_ops_resource_history   [nc/routes/ops.py]
   392  GET              /api/ops/version                                 api_ops_version   [nc/routes/ops.py]
   238  GET              /api/outcomes                                    api_outcomes   [nc/routes/auskunft.py]
   328  POST             /api/overlay/config                              api_overlay_config   [nc/routes/overlay.py]
   295  POST             /api/overlay/event                               api_overlay_event   [nc/routes/overlay.py]
   173  GET              /api/overlay/state                               api_overlay_state   [nc/routes/overlay.py]
   269  GET              /api/profile/<username>                          api_profile   [nc/routes/beobachtung.py]
   591  POST             /api/profile/lookup-bulk                         api_profile_lookup_bulk   [nc/routes/beobachtung.py]
   566  GET              /api/profile/snapshots/<username>                api_profile_snapshots   [nc/routes/beobachtung.py]
   308  GET              /api/public/stats                                api_public_stats   [nc/routes/auskunft.py]
   144  GET              /api/pulse                                       api_pulse   [nc/routes/auskunft.py]
   998  GET              /api/rec/classify/<int:rec_id>                   api_rec_classify   [nc/routes/recordings.py]
  1155  GET              /api/rec/compress-candidates                     api_rec_compress_candidates   [nc/routes/recordings.py]
  1183  GET              /api/rec/orphans                                 api_rec_orphans   [nc/routes/recordings.py]
  1203  POST             /api/rec/orphans/clean                           api_rec_orphans_clean   [nc/routes/recordings.py]
   985  GET              /api/rec/quality/<int:rec_id>                    api_rec_quality   [nc/routes/recordings.py]
  1101  POST             /api/rec/retention/apply                         api_rec_retention_apply   [nc/routes/recordings.py]
  1054  POST             /api/rec/retention/preview                       api_rec_retention_preview   [nc/routes/recordings.py]
  1015  GET              /api/rec/timeline/<username>                     api_rec_timeline   [nc/routes/recordings.py]
   347  GET              /api/recording-attempts                          api_recording_attempts   [nc/routes/auskunft.py]
   653  GET/POST         /api/recordings/<int:rid>/annotations            api_recording_annotations   [nc/routes/recordings.py]
   648  POST             /api/recordings/<int:rid>/bookmark               api_recording_bookmark   [nc/routes/recordings.py]
   696  POST             /api/recordings/<int:rid>/fingerprint            api_recording_fingerprint   [nc/routes/recordings.py]
   577  GET              /api/recordings/<int:rid>/inspect                api_recording_inspect   [nc/routes/recordings.py]
   913  POST             /api/recordings/<int:rid>/label                  api_recording_label   [nc/routes/recordings.py]
   670  GET              /api/recordings/<int:rid>/manifest               api_recording_manifest   [nc/routes/recordings.py]
   631  GET/POST/DELETE  /api/recordings/<int:rid>/notes                  api_recording_notes   [nc/routes/recordings.py]
   604  GET              /api/recordings/<int:rid>/quality                api_recording_quality   [nc/routes/recordings.py]
   887  POST             /api/recordings/<int:rid>/rating                 api_recording_rating   [nc/routes/recordings.py]
   750  POST             /api/recordings/<int:rid>/restore                api_recording_restore   [nc/routes/recordings.py]
   846  POST             /api/recordings/<int:rid>/star                   api_recording_star   [nc/routes/recordings.py]
   745  POST             /api/recordings/<int:rid>/trash                  api_recording_trash   [nc/routes/recordings.py]
   678  GET              /api/recordings/<int:rid>/waveform               api_recording_waveform   [nc/routes/recordings.py]
   467  POST             /api/recordings/<int:tracking_id>/stop           api_recording_stop   [nc/routes/recordings.py]
   930  GET              /api/recordings/by-label/<label>                 api_recordings_by_label   [nc/routes/recordings.py]
   555  GET              /api/recordings/daily                            api_recordings_daily   [nc/routes/recordings.py]
   808  POST             /api/recordings/dedup-scan                       api_dedup_scan   [nc/routes/recordings.py]
   963  GET              /api/recordings/disconnects                      api_recording_disconnects   [nc/routes/recordings.py]
   948  GET              /api/recordings/labels                           api_recordings_labels   [nc/routes/recordings.py]
   511  GET              /api/recordings/list                             api_recordings_list   [nc/routes/recordings.py]
   740  POST             /api/recordings/manual/<int:mid>/stop            api_manual_stop   [nc/routes/recordings.py]
   726  GET              /api/recordings/manual/list                      api_manual_list   [nc/routes/recordings.py]
   709  POST             /api/recordings/manual/start                     api_manual_start   [nc/routes/recordings.py]
   766  GET              /api/recordings/overview                         api_recordings_overview   [nc/routes/recordings.py]
  1362  GET              /api/recordings/session/<sid>                    api_recording_session   [nc/routes/recordings.py]
  1516  POST             /api/recordings/session/<sid>/join               api_recording_session_join   [nc/routes/recordings.py]
  1326  GET              /api/recordings/sessions                         api_recording_sessions   [nc/routes/recordings.py]
   866  GET              /api/recordings/starred                          api_recordings_starred   [nc/routes/recordings.py]
   755  GET              /api/recordings/trash                            api_trash_list   [nc/routes/recordings.py]
   517  POST             /api/restream/<int:rid>/delete                   api_restream_delete   [nc/routes/restream.py]
   495  POST             /api/restream/<int:rid>/edit                     api_restream_edit   [nc/routes/restream.py]
   561  POST             /api/restream/<int:rid>/start                    api_restream_start   [nc/routes/restream.py]
   578  POST             /api/restream/<int:rid>/stop                     api_restream_stop   [nc/routes/restream.py]
   630  GET              /api/restream/chatfeed                           api_restream_chatfeed   [nc/routes/restream.py]
   464  POST             /api/restream/create                             api_restream_create   [nc/routes/restream.py]
   279  GET              /api/restream/deck                               api_restream_deck   [nc/routes/restream.py]
   768  GET              /api/restream/figur                              api_restream_figur   [nc/routes/restream.py]
   774  POST             /api/restream/figur                              api_restream_figur_setzen   [nc/routes/restream.py]
   172  GET              /api/restream/health                             api_restream_health   [nc/routes/restream.py]
   652  POST             /api/restream/layout                             api_restream_layout   [nc/routes/restream.py]
   427  GET              /api/restream/list                               api_restream_list   [nc/routes/restream.py]
   698  GET              /api/restream/pausenbild                         api_restream_pausenbild   [nc/routes/restream.py]
   718  POST             /api/restream/pausenbild                         api_restream_pausenbild_hochladen   [nc/routes/restream.py]
   744  DELETE           /api/restream/pausenbild                         api_restream_pausenbild_zuruecksetzen   [nc/routes/restream.py]
   705  GET              /api/restream/pausenbild/bild                    api_restream_pausenbild_bild   [nc/routes/restream.py]
   140  POST             /api/restream/report                             api_restream_report   [nc/routes/restream.py]
   591  POST             /api/restream/start_all                          api_restream_start_all   [nc/routes/restream.py]
   617  POST             /api/restream/stop_all                           api_restream_stop_all   [nc/routes/restream.py]
   205  GET              /api/restream/testpush                           api_testpush_status   [nc/routes/restream.py]
   230  POST             /api/restream/testpush                           api_testpush_run   [nc/routes/restream.py]
   402  GET              /api/restream/verify                             api_restream_verify   [nc/routes/restream.py]
   187  GET              /api/retention/preview                           api_retention_preview   [nc/routes/wartung.py]
   207  POST             /api/retention/run                               api_retention_run   [nc/routes/wartung.py]
   619  POST             /api/schedule/add                                api_schedule_add   [nc/routes/settings.py]
   609  GET              /api/schedule/list                               api_schedule_list   [nc/routes/settings.py]
   649  POST             /api/schedule/remove                             api_schedule_remove   [nc/routes/settings.py]
    66  POST             /api/scheduler/add                               api_scheduler_add   [nc/routes/scheduler.py]
    87  POST             /api/scheduler/delete                            api_scheduler_delete   [nc/routes/scheduler.py]
    53  GET              /api/scheduler/list                              api_scheduler_list   [nc/routes/scheduler.py]
   103  POST             /api/scheduler/toggle                            api_scheduler_toggle   [nc/routes/scheduler.py]
   366  GET              /api/search                                      api_search   [nc/routes/auskunft.py]
    94  GET              /api/selftest                                    api_selftest   [nc/routes/selbsttest.py]
   456  GET              /api/shield/stats                                api_shield_stats   [nc/routes/auskunft.py]
   128  GET              /api/stats                                       api_stats   [nc/routes/stats.py]
   219  GET              /api/stats/failures-by-pattern                   api_failures_by_pattern   [nc/routes/stats.py]
   214  GET              /api/stats/tiktok-status                         api_tiktok_status   [nc/routes/stats.py]
   274  GET              /api/stats/timeline                              api_stats_timeline   [nc/routes/stats.py]
   114  GET              /api/storage                                     api_storage   [nc/routes/wartung.py]
   120  POST             /api/storage/cleanup                             api_storage_cleanup   [nc/routes/wartung.py]
   579  GET              /api/stream/inspect/<username>                   api_stream_inspect   [nc/routes/beobachtung.py]
   398  GET              /api/stream/timeline                             api_stream_timeline   [nc/routes/beobachtung.py]
   428  GET              /api/stream/transcript                           api_stream_transcript   [nc/routes/beobachtung.py]
   126  GET              /api/streamer/compare                            api_streamer_compare   [nc/routes/streamer.py]
   273  POST             /api/streamer/delete/<username>                  api_streamer_delete   [nc/routes/streamer.py]
    88  GET              /api/streamer/detail                             api_streamer_detail   [nc/routes/streamer.py]
   298  GET              /api/streamer/digest/<username>                  api_streamer_digest   [nc/routes/streamer.py]
   230  GET              /api/streamer/dormant                            api_streamer_dormant   [nc/routes/streamer.py]
   254  GET              /api/streamer/exists/<username>                  api_streamer_exists   [nc/routes/streamer.py]
   185  GET              /api/streamer/journal/<username>                 api_streamer_journal   [nc/routes/streamer.py]
   150  GET/POST         /api/streamer/priority/<username>                api_streamer_priority   [nc/routes/streamer.py]
   210  GET              /api/streamer/watchlist                          api_streamer_watchlist   [nc/routes/streamer.py]
    56  GET              /api/streamers/wall                              api_streamers_wall   [nc/routes/streamer.py]
   219  GET              /api/summary/preview                             api_summary_preview   [nc/routes/auskunft.py]
    75  GET              /api/system                                      api_system   [nc/routes/systemlage.py]
   117  GET              /api/system-resources                            api_system_resources   [nc/routes/health.py]
   179  GET              /api/system/check_timing                         api_check_timing   [nc/routes/systemlage.py]
   119  GET              /api/system/config_drift                         api_config_drift   [nc/routes/systemlage.py]
   142  GET              /api/system/config_snapshot                      api_system_config_snapshot   [nc/routes/systemlage.py]
   242  GET              /api/system/preflight                            api_system_preflight   [nc/routes/systemlage.py]
   106  GET              /api/system/preflight_history                    api_system_preflight_history   [nc/routes/systemlage.py]
   379  GET              /api/system/resilience                           api_system_resilience   [nc/routes/systemlage.py]
   389  GET              /api/tags                                        api_tags_list   [nc/routes/auskunft.py]
   189  GET              /api/top                                         api_top   [nc/routes/auskunft.py]
   240  GET              /api/trackings                                   api_trackings   [nc/routes/trackings.py]
   463  POST             /api/trackings/<int:tid>/collection              api_tracking_collection   [nc/routes/trackings.py]
   492  POST             /api/trackings/<int:tid>/max-duration            api_tracking_max_duration   [nc/routes/trackings.py]
   410  GET/POST         /api/trackings/<int:tid>/priority                api_tracking_priority   [nc/routes/trackings.py]
   425  POST             /api/trackings/<int:tid>/quick-restart           api_tracking_quick_restart   [nc/routes/trackings.py]
   521  GET              /api/trackings/<int:tid>/settings                api_tracking_settings   [nc/routes/trackings.py]
   396  GET/POST/DELETE  /api/trackings/<int:tid>/tags                    api_tracking_tags   [nc/routes/trackings.py]
   271  POST             /api/trackings/<int:tracking_id>/notes           api_tracking_notes   [nc/routes/trackings.py]
   316  POST             /api/trackings/<int:tracking_id>/pause           api_tracking_pause   [nc/routes/trackings.py]
   340  POST             /api/trackings/<int:tracking_id>/recheck         api_tracking_recheck   [nc/routes/trackings.py]
   327  POST             /api/trackings/<int:tracking_id>/resume          api_tracking_resume   [nc/routes/trackings.py]
   167  POST             /api/trackings/bulk                              api_trackings_bulk   [nc/routes/trackings.py]
   285  GET              /api/trackings/export                            api_trackings_export   [nc/routes/trackings.py]
   136  GET              /api/trackings/groups                            api_trackings_groups   [nc/routes/trackings.py]
   377  GET              /api/trackings/tags-map                          api_trackings_tags_map   [nc/routes/trackings.py]
   434  GET              /api/trackings/watchlist-export                  api_watchlist_export   [nc/routes/trackings.py]
   265  GET              /api/trend-7d                                    api_trend_7d   [nc/routes/auskunft.py]
   122  POST             /api/tunnel/set                                  api_tunnel_set   [nc/routes/ops.py]
   101  GET              /api/tunnel/status                               api_tunnel_status   [nc/routes/ops.py]
   133  POST             /api/tunnel/test                                 api_tunnel_test   [nc/routes/ops.py]
   114  POST             /api/tunnel/toggle                               api_tunnel_toggle   [nc/routes/ops.py]
   125  GET              /api/twitch/oauth/callback                       api_twitch_oauth_callback   [nc/routes/twitch.py]
    77  POST             /api/twitch/oauth/redirect                       api_twitch_oauth_redirect   [nc/routes/twitch.py]
   101  GET              /api/twitch/oauth/start                          api_twitch_oauth_start   [nc/routes/twitch.py]
    55  GET              /api/twitch/oauth/status                         api_twitch_oauth_status   [nc/routes/twitch.py]
   454  GET              /api/update/backups                              api_update_backups   [nc/routes/ops.py]
   420  GET              /api/update/check                                api_update_check   [nc/routes/ops.py]
   479  POST             /api/update/restart                              api_update_restart   [nc/routes/ops.py]
   459  POST             /api/update/rollback                             api_update_rollback   [nc/routes/ops.py]
   442  POST             /api/update/start                                api_update_start   [nc/routes/ops.py]
   435  GET              /api/update/status                               api_update_status   [nc/routes/ops.py]
   251  GET              /api/userstats                                   api_userstats   [nc/routes/auskunft.py]
   317  GET              /api/version                                     api_version   [nc/routes/auskunft.py]
    53  GET/POST         /api/webhooks                                    api_webhooks   [nc/routes/webhooks.py]
    93  DELETE           /api/webhooks/<int:wid>                          api_webhook_delete   [nc/routes/webhooks.py]
   124  POST             /api/webhooks/<int:wid>/test                     api_webhook_test   [nc/routes/webhooks.py]
   108  POST             /api/webhooks/<int:wid>/toggle                   api_webhook_toggle   [nc/routes/webhooks.py]
   131  GET              /api/youtube/oauth/callback                      api_youtube_oauth_callback   [nc/routes/youtube.py]
   152  POST             /api/youtube/oauth/forget                        api_youtube_oauth_forget   [nc/routes/youtube.py]
   164  POST             /api/youtube/oauth/logout                        api_youtube_oauth_logout   [nc/routes/youtube.py]
    89  POST             /api/youtube/oauth/redirect                      api_youtube_oauth_redirect   [nc/routes/youtube.py]
   113  GET              /api/youtube/oauth/start                         api_youtube_oauth_start   [nc/routes/youtube.py]
    67  GET              /api/youtube/oauth/status                        api_youtube_oauth_status   [nc/routes/youtube.py]
   199  GET              /api/youtube/sendrate                            api_youtube_sendrate   [nc/routes/youtube.py]
    73  GET              /fonts/<name>                                    schrift   [nc/routes/schriften.py]
    66  GET              /fonts/schriften.css                             schriften_css   [nc/routes/schriften.py]
   470  GET              /metrics                                         api_prometheus_metrics   [nc/routes/beobachtung.py]
   135  GET              /overlay/chat                                    overlay_chatbild   [nc/routes/overlay.py]
   150  GET              /overlay/chat.json                               overlay_chatbild_daten   [nc/routes/overlay.py]
```

## Discord-Slash-Commands in discordbot.py (67)

```
  2739  /about                  Ueber diesen Bot
  1273  /ai                     
  2739  /aireset                KI-Kontext zuruecksetzen
  1725  /ask                    
  1374  /assign_role            
  1432  /ban                    
  2695  /botstats               
  2739  /brain                  Brain-Lage: Regeln, Agenten, Empfehlungen
  2739  /bulkadd                Mehrere User auf einmal tracken · a b c
  2739  /cleanup                Alte Aufnahmen aufraeumen
  1998  /clearwarns             
  2659  /clip                   
  2644  /clipoftheweek          
  1861  /clips                  
  2739  /cookies                Cookie-Status — mit 'holen' selbst beziehen · [holen]
  1329  /create_category        
  1300  /create_channel         
  1364  /create_group           
  1339  /create_role            
  1315  /create_voice           
  1602  /daily                  
  2739  /diag                   Vollstaendige Diagnose
  2739  /einnahmen              Einnahmen und Spenden
  1754  /event                  
  1796  /events                 
  1901  /follow                 
  1890  /help                   
  1420  /kick                   
  1574  /leaderboard            
  2739  /live                   Live-Status sofort pruefen · @user
  1848  /livenow                
  2739  /logs                   Letzte Fehler aus dem Log
  2739  /pause                  Tracking pausieren · @user
  1876  /post_test              
  1686  /profile                
  1465  /purge                  
  2739  /quelle                 Stream-Quellen eines Live-Nutzers messen (alle Wege, ffprobe
  2739  /quota                  Speicher-Quota
  1561  /rank                   
  1836  /recstatus              
  1386  /remove_role            
  2739  /report                 Azrael-Sentinel-Wochenreport
  1286  /restream_status        
  2739  /resume                 Tracking fortsetzen · @user
  1398  /set_channel_perms      
  1525  /setup_community        
  1542  /setup_targets          
  1822  /spenden                
  1935  /stats                  
  1245  /status                 
  2739  /stoprec                Laufende Aufnahme sauber beenden · @user
  2036  /streaminfo             
  2739  /summary                Tageszusammenfassung
  2739  /sysres                 System-Ressourcen
  2739  /teststream             Recorder-Selbsttest · @user
  2739  /tiktok                 Profil-Analyse eines TikTok-Accounts · ‹name›
  1444  /timeout                
  2008  /topstreamers           
  2739  /topusers               Top-Streamer nach Aufnahmen
  1154  /track                  
  2739  /track_exact            Exakten Usernamen tracken (ohne Korrektur) · ‹name›
  1258  /tracklist              
  1917  /unfollow               
  2739  /unpause                Auto-pausierte Quelle wieder aktivieren · @user
  1207  /untrack                
  1956  /warn                   
  1984  /warnings               
```

## Discord-Events in discordbot.py (4)

```
  2843  on_member_join
  2800  on_message
  2760  on_raw_reaction_add
  2880  on_ready
```

## Top-Level-Symbole in telegramversand.py (10 Funktionen)

```
   464-468    _fehler_meldung
   565-593    _nachteilen
   596-626    _neu_kodiert
   471-534    _teile_bereiten
   416-441    _teile_freigeben
   401-413    _teile_holen
   537-562    _teilen_oder_reparieren
    59-74     konfiguriere
    77-384    split_and_send_video
   444-461    teil_pause_s
```

## Top-Level-Symbole in discordbot.py (70 Funktionen)

```
  2143-2194   _award_xp
  1479-1495   _bereiche_bericht
   561-572    _clip_kopieren
  2359-2388   _clip_week_leader
  2412-2423   _clipoftheweek_loop
   672-725    _clips_einsortieren
  2999-3063   _community_events_loop
   363-372    _dc_abbruch_melden
  2113-2119   _dc_bereit
  2070-2092   _dc_client
   346-360    _dc_fehlerart
  2095-2104   _dc_offen
  2122-2134   _dc_warten
  3103-3138   _disc_automod_check
   479-484    _disc_sprache_setzen
  2197-2245   _discord_ai_automod
   897-939    _discord_automod
  2248-2268   _discord_azrael_reply
  2563-2956   _discord_run_once
   253-330    _discord_start
   375-429    _ensure_discord_invite
  2962-2996   _ensure_error_channel
   508-521    _ensure_rank_roles
  1117-1131   _ensure_team_roles
  3066-3096   _error_channel_loop
   956-970    _follow_erlaubt
   615-619    _getrackte_nutzer
   949-953    _guard
   830-894    _handle_voice_ai
   487-505    _is_admin
   587-612    _link_video
  2313-2321   _liveboard_loop
   973-975    _name_ungueltig
  1011-1045   _on_level_up
   753-754    _par_chat_id
  2391-2409   _post_clip_of_week
  2324-2342   _post_weekly_digest
   524-550    _provision_base_channels
   988-1008   _rang_pruefen
   978-985    _rang_satz
  1828-1924   _reg_betrieb
  1498-1591   _reg_community_setup
  1594-1675   _reg_daily_profil
  1718-1815   _reg_frage_events
  1232-1288   _reg_info
  1412-1476   _reg_moderation
  1678-1715   _reg_profil
  1355-1409   _reg_rollen
  1291-1352   _reg_server
  1818-1825   _reg_spenden
  1927-2019   _reg_streamer
  2022-2067   _reg_system
  1145-1229   _reg_tracking
  1080-1114   _run_tg_handler
   816-827    _shim_chat_id
  2521-2550   _stern_an_telegram
  2553-2560   _stern_anspruch_zurueck
  2426-2518   _stern_highlight
   170-232    _uebernehmen
   575-584    _umzugsmarken
  2277-2310   _update_liveboard
   802-813    _voice_dauer
   773-780    _voice_max_s
   783-799    _voice_zulassen
  2345-2356   _weekly_digest_loop
   553-558    _ziel_guild
   622-669    _ziele_abgleichen
   734-750    _ziele_sync_loop
   728-731    _ziele_takt_min
   235-238    starte
```

## Top-Level-Symbole in bot.py (626 Funktionen, 4 Klassen)

```
 27955-27977  _abbruch_datenbank_unlesbar
  2976-2977   _abo_key
  2997-3015   _abo_probe_dump
 28079-28095  _abschied_wachen
 28098-28116  _abschluss
 17751-17758  _ad_allowlist
 18914-18920  _agent_for
 18923-18939  _ai_telemetry
 19582-19600  _alert
 23235-23285  _alert_monitor_loop
 20319-20376  _alte_beilagen_einsammeln
 23672-23734  _announce_loop
  3928-3938   _anthropic_key
  3941-3943   _anthropic_model
 11026-11029  _arg_int
  2968-2973   _as_dict
 27641-27650  _async_exc_handler
 19803-19825  _audio_tap_cmd
 20888-20947  _audio_tap_melden
 19839-19863  _audio_tap_sammler
 24007-24056  _aufnahme_an_server
 10360-10397  _aufnahme_beim_stopp_sichern
 20261-20282  _aufnahme_chat_ausklang
 20245-20258  _aufnahme_chat_beginnen
 20404-20425  _aufnahme_chat_dienst
 20629-20701  _aufnahme_chat_einarbeiten
 20240-20242  _aufnahme_chat_modus
 20428-20477  _aufnahme_chat_nachtrag
 20285-20316  _aufnahme_chat_vormerken
 20395-20401  _aufnahme_chat_wecken
 26757-26759  _aufnahme_deckel
 20480-20506  _aufnahme_fertigmachen
 23921-23990  _aufnahme_nach_discord
 10400-10418  _aufnahme_platz_frei
 10285-10330  _aufnahme_verteilen
 28043-28063  _aufnahmen_abschliessen
 27980-28040  _aufraeumen
 24938-24947  _auszeit_gescheitert
 11318-11387  _auth_cookie
 11272-11314  _auth_guard
  2196-2201   _auto_on
 21603-21629  _auto_restream_loop
 15027-15060  _avatar_figur_anwenden
 14662-14675  _avatar_figur_melden
 14989-15024  _avatar_figur_tauschen
 14617-14659  _avatar_frames_laden
 14678-14716  _avatar_mund_laden
 14719-14735  _avatar_mundlage
  1311-1328   _avatar_pfade
 14738-14752  _avatar_satz_fehlt
 14755-14815  _avatar_satz_laden
 24921-24924  _azrael_angesprochen
 17801-17814  _azrael_brain_kontext
 25060-25080  _azrael_broadcast_reply
 24872-24903  _azrael_chat_reply
 24844-24869  _azrael_chat_should_reply
 24988-24990  _azrael_gate_cfg
  4474-4490   _azrael_ki
 18942-18956  _azrael_live_state
  4493-4516   _azrael_lokal
 24927-24932  _azrael_nur_lesend
 22681-22695  _azrael_overlay_state
 18998-19006  _azrael_persona_kern
 19461-19518  _azrael_proactive_loop
 24906-24918  _azrael_quote
 18762-18818  _azrael_reaction_to_chats
 24993-25000  _azrael_reply_all_chats
  4519-4534   _azrael_schweigt_melden
 24831-24841  _azrael_self_names
 25028-25057  _azrael_send_to
 14578-14614  _azrael_spricht
 15189-15202  _azrael_stimme_stumm
 18962-18995  _azrael_system
 23369-23372  _backup_active
 23450-23463  _backup_loop
  5739-5762   _betreiber_pruefen
 26846-26850  _betrieb
 27714-27723  _brain_crowdsec_snap
 27882-27885  _brain_db_health
 26043-26083  _brain_fragen
 23156-23165  _brain_growth_loop
 11727-11754  _brain_growth_snapshot
  2887-2921   _brain_hint_delay
 27786-27821  _brain_moderation_snap
  7075-7103   _brain_notify
 27888-27910  _brain_recording_snap
 27726-27783  _brain_restream_health
 27913-27926  _brain_tiktok_status_snap
 12568-12589  _browser_push
 15270-15274  _build_restream_cmd
  5765-5792   _can_stop_tracking
  2307-2329   _capture_set_cookies
 13200-13203  _cfg_get
 13206-13208  _cfg_set
 22344-22383  _channel_set_all
 13643-13646  _chat_connected
 13649-13665  _chat_disconnected
 20389-20392  _chat_einarbeiten_async
 19192-19212  _chat_hype
  9776-9806   _chat_is_forum
 24950-24982  _chat_ki_einstufen
 20209-20234  _chat_listener_abbauen
 19215-19227  _chat_meme_pruefen
  9948-9983   _chat_migriert
  9986-9987   _chat_migriert_async
 13679-13681  _chat_sanitize
 13628-13640  _chat_stat
  4346-4358   _check_ai_models_sync
 11922-11965  _classify_pool_anonymity
   935-957    _claude_chat_sync_metered
 11071-11077  _client_ip
 24473-24487  _clip_chat_ass
 23818-23864  _clip_prune
 23867-23877  _clip_recfile_for
 24384-24461  _clip_schneiden
 24490-24496  _clip_should_velocity
 24059-24145  _clip_to_discord
 20590-20595  _clips_abwarten
  4128-4137   _close_ai_session
 25111-25126  _cohost_broadcast
 25096-25097  _cohost_cfg
 25153-25165  _cohost_fire_highlight
 25100-25108  _cohost_gate
 25129-25150  _cohost_highlight
  7453-7514   _cookie_alarm_loop
  2397-2398   _cookie_autofetch_info
  2381-2385   _cookie_autorefresh_info
 27311-27333  _cookie_bezug_loop
 27336-27361  _cookie_bezug_runde
  2284-2288   _cookie_header
 11080-11085  _cookie_sicher
  2410-2424   _cookies_selbst_holen
  4624-4626   _create_index_safe
  7339-7366   _daily_summary_loop
  3454-3479   _darf_ytdlp_nachschlagen
 12736-12757  _dashboard_adresse
 11100-11104  _dashboard_hostnamen
  1593-1623   _dashboard_trackings_umziehen
 24464-24470  _datei_weg
 23209-23232  _db_maintenance_loop
  7289-7336   _db_vacuum_loop
 12760-12769  _deck_intern_url
 17774-17798  _detect_foreign_ad
  1874-1885   _diag_path_owner
 19282-19327  _director_finalize
 20878-20885  _director_for
 19231-19279  _director_mark
 24297-24300  _disc_state_get
 24303-24310  _disc_state_set
 23993-24004  _discord_aufnahme_gilden
 23137-23146  _discord_bot_starten
 23100-23111  _discord_einladung_merken
 23149-23153  _discord_invite
 23114-23134  _discord_kontext
 24258-24294  _discord_live_thread
 19521-19533  _discord_notify
 23072-23097  _discord_ops_alert
 24156-24254  _discord_post_user
 23737-23743  _discord_stop
  7369-7450   _disk_alarm_loop
 27182-27233  _disk_autoclean
 27497-27510  _disk_guard_loop
 14557-14564  _drossel_hoeher
 14553-14554  _drossel_stufe
 14567-14575  _drossel_zuruecksetzen
 12938-12940  _dump_all_threads
 26853-26867  _einstellungen_startzeile
  2456-2537   _ensure_cookie_file_netscape
  9877-9880   _ensure_notify_topic
 12072-12109  _ensure_proxy_ready
  9816-9839   _ensure_topic
   778-780    _env_int
   783-785    _env_int_range
 19566-19579  _event_webhook
 13426-13439  _evolution_loop
  6481-6515   _extract_file_payload
  1575-1590   _fanout_ziele
 28119-28184  _fatal_vom_botteil
 26762-26777  _fd_grenze_anheben
  5307-5317   _fehler_text
 11017-11023  _feld_falsch_handler
 11821-11839  _fetch_proxy_list
 20178-20206  _fetch_tiktok_room_id
   863-866    _ff_cmd
 20603-20626  _ffprobe_masse
 14481-14497  _fifo_schreiber_wecken
 14269-14274  _find_chromium
  3849-3851   _find_external_recorder
  2600-2602   _find_stream_urls
 13249-13274  _fire_webhooks
  8407-8417   _fork_safe
   968-981    _freeai_chat_sync_metered
  4116-4125   _get_ai_session
  8235-8275   _get_live_info
  3297-3304   _get_resolve_semaphore
  8948-9383   _handle_single_tracking
 26966-26968  _hb
 26971-26988  _hb_while
 21856-21867  _healthz_fuer_aufrufer
 27012-27040  _heap_zurueckgeben
 11391-11408  _herkunft_guard
 13693-13695  _highlight_cfg
 13698-13727  _highlight_observe
 12772-12782  _htmlov_basis_url
 14341-14349  _htmlov_bild_schreiben
 14310-14338  _htmlov_dauerbrowser
 14289-14307  _htmlov_screenshot_cmd
 14277-14286  _htmlov_url
 19865-19875  _httpx_proxy
 13282-13294  _in_quiet_hours
 27941-27952  _init_db_oder_abbruch
 28798-28829  _install_fast_eventloop
 10911-10965  _install_fast_json
 12943-12959  _install_faulthandler
 21649-21658  _intel_ensure_schema
 21701-21736  _intel_index_loop
 21670-21685  _intel_index_one
 21661-21667  _intel_semantic
  5717-5737   _is_authorized
  8774-8795   _is_dead
  2096-2103   _is_process_running
  7105-7112   _is_quiet_hours
  1464-1473   _is_upload_window
  5139-5154   _iso
 11088-11097  _ist_lokal
 11000-11013  _json_error_handler
  5974-5985   _kein_handle_text
  4190-4209   _ki_nach_deckwahl
  4267-4276   _ki_rueckfall_melden
  8649-8656   _kick_cluster_gefunden
  8584-8646   _kick_cluster_weiter
  7154-7196   _kick_follower_count
  7138-7141   _kick_slug
  8554-8581   _kick_ws_pause
 27929-27938  _kickmod_boot
 11457-11474  _koerper_guard
 22579-22590  _kokoro_melden
 22593-22607  _kokoro_sagen
 27277-27280  _lagebild_discord_aufnahme
 27290-27294  _lagebild_kick_chat
 27283-27287  _lagebild_overlay
 27297-27299  _lagebild_spendenziel
 27264-27274  _lagebild_upload
 13311-13313  _latest_popularity
  2030-2039   _laufstand
 27452-27494  _laufstand_loop
 26890-26928  _leistung_erheben
  8124-8151   _link_video_senden
  8935-8946   _live_check_frist_melden
  3031-3044   _live_ohne_stream
 21286-21335  _live_react_loop
 20950-21272  _live_react_worker
  3697-3811   _live_status_aufloesen
 18821-18832  _live_transcript_push
 21274-21284  _live_users
 19388-19458  _living_title_loop
 23375-23447  _local_backup_scan
  5073-5102   _lock_update
 10982-10996  _log_5xx
 26931-26963  _log_schleuse_pruefen
   853-860    _log_sicher
 15282-15294  _looks_like_codec_err
 15277-15279  _looks_like_source_expired
  8493-8502   _loop_erholt
  8459-8490   _loop_fehler
 12962-12971  _loop_heartbeat
 26668-26701  _loop_lag_monitor
 26715-26735  _loop_stockung_melden
 26738-26748  _loop_takt_starten
 12974-13047  _loop_watchdog_thread
 18698-18715  _loyalty_add
 18689-18695  _loyalty_get
 18718-18726  _loyalty_top
  5418-5437   _manual_status
  8797-8798   _mark_dead
 12292-12308  _marketing_loop
 25007-25025  _maybe_handle_command
 27596-27620  _maybe_hype_clip
 23787-23815  _meme_klassifizieren
 20509-20511  _meme_reel_an
 20514-20587  _meme_zusammenschnitt
  4611-4616   _migrate_columns
 25295-25306  _mod_is_exempt
 25309-25314  _mod_warn_first
 25317-25320  _mod_warn_text
 13468-13487  _modlog
 13451-13465  _modlog_schreiben
  1119-1121   _multistream_targets
  3482-3518   _nachschlag_ytdlp
  8420-8421   _nc_create_subprocess_exec
  8424-8425   _nc_create_subprocess_shell
 12406-12423  _news_loop
 13510-13512  _normalize_ingest
  2818-2835   _note_check_duration
  9871-9874   _notify_topic_name
  4212-4217   _nur_free
  4220-4224   _nur_free_sync
  4227-4264   _nur_lokal_sync
  3022-3028   _offline_ergebnis
  3521-3544   _ohne_url_melden
 18847-18855  _oracle_memories
 19142-19176  _oracle_memorize
 18858-18871  _oracle_persona
 18840-18844  _oracle_recent_text
 13916-13917  _ov_atomic_write
 13907-13909  _ov_bar
 17679-17691  _ov_clip_text
 13912-13913  _ov_oneline
 14006-14067  _overlay_kanalweit
 22730-22788  _overlay_push
 14223-14266  _overlay_render_size
 14070-14097  _overlay_sendebild_schreiben
 13579-13583  _overlay_session_reset
 22697-22699  _overlay_src_ok
 13926-13938  _overlay_takt
 17761-17771  _own_invites
 19664-19679  _parakeet_melden
 14218-14220  _parse_size
 15254-15263  _pause_avatar_feeder
  7769-7802   _pause_resume_cmd
  2335-2379   _persist_refreshed_cookies
  2238-2270   _pick_checked_pull_proxy
 11154-11169  _pin_auth_value
 11261-11262  _pin_clear_fail
 11225-11228  _pin_global_gesperrt
 11175-11186  _pin_hmac_schluessel
 11231-11238  _pin_locked
 11241-11258  _pin_note_fail
 11189-11213  _pin_ok
 22481-22506  _piper_pick_model
 22610-22675  _piper_say
 13211-13246  _post_json_threaded
 14197-14215  _probe_video_size
  2124-2141   _proc_is_recorder
 12041-12069  _proxy_pool_refresh_loop
  2204-2235   _proxy_report_recording
  9522-9606   _pruef_runde
  9481-9519   _pruefstand_melden
 26797-26808  _pruefung_verworfen
 12928-12930  _prune_stall_dumps
  2401-2407   _pull_proxy_still
 19537-19563  _push_notify
 11477-11479  _pwa_dir
 11890-11907  _quick_validate_proxy
 13277-13279  _quiet_hours_config
 11420-11453  _rate_guard
  3047-3075   _raumsperre_fragen
 18659-18665  _react_warn
  8322-8361   _reap_proc
 11107-11123  _rebinding_melden
 10215-10282  _rec_auto_abschalten
 10162-10212  _rec_frueh_getrennt
 10027-10107  _rec_kategorie_melden
 10110-10159  _rec_totstreak_fortschreiben
  2858-2880   _record_check_outcome
   848-850    _redact_stream_urls
 11968-12038  _refresh_proxy_pool
  2635-2726   _resolve_via_html
  3078-3274   _resolve_via_webcast_api_v2
  3342-3430   _resolve_via_ytdlp
 24530-24659  _resolve_youtube_ingest
  2611-2632   _resolver_stumm
 13562-13573  _restream_active_sources
 14818-14973  _restream_avatar_feeder_start
 14976-14986  _restream_avatar_feeder_stop
 20704-20842  _restream_chat_guardian
 13730-13815  _restream_chat_push
 13892-13902  _restream_chat_push_async
 14500-14517  _restream_chatbild_start
 27824-27879  _restream_durchreicher
 15236-15251  _restream_fueller_cmd
 14352-14478  _restream_html_overlay_start
 14520-14540  _restream_html_overlay_stop
 21587-21600  _restream_liste_abgleichen
 13521-13544  _restream_overlay_files
 21338-21370  _restream_platform_state
 21546-21581  _restream_resume_after_restart
 13846-13863  _restream_soll_schreiben
 13866-13889  _restream_status_schreiben
 15112-15186  _restream_tts_enqueue_wav
 14143-14191  _restream_tts_feeder
 14140-14141  _restream_tts_fifo_path
 15063-15094  _restream_tts_start
 15096-15110  _restream_tts_stop
 21376-21543  _restream_verify_loop
 23340-23352  _retention_loop
 23334-23337  _retention_scan
  2979-2981   _room_is_abo
  6518-6673   _run_ai_call
 13070-13083  _run_async_from_flask
 28787-28795  _run_selfcheck_and_exit
 23355-23366  _s3_client
  8824-8894   _safe_send
  5381-5397   _sample_net_throughput
 28767-28784  _sc_bericht
 28708-28764  _sc_dienste
 28615-28705  _sc_ki_und_stimme
 28566-28612  _sc_umgebung
  2924-2954   _schedule_next_check
 23288-23331  _scheduler_loop
  4619-4621   _schema_pk
 13086-13091  _scraper_session
 25323-25362  _screen_full
 12468-12505  _sec_headers
  2595-2597   _select_stream_from_data_section
 28476-28563  _selfcheck
  9883-9917   _send_live_notice
  1487-1491   _should_defer_upload
 23880-23918  _shrink_for_discord
 11482-11515  _sicheres_ziel
 23168-23206  _sicherheits_erinnerung_loop
 27517-27534  _sign_health_check
 27537-27556  _sign_health_loop
  5157-5187   _sitzung_bestimmen
 21836-21849  _sparen_lage
  8437-8448   _spawn
 29220-29250  _spawn_from_flask
 26811-26817  _speicher_maps
 26820-26835  _speicher_pflegen
 19877-20175  _start_chat_listener
 26780-26794  _start_gesperrt
 13050-13067  _start_loop_watchdog
 12354-12403  _stats_loop
 12333-12336  _stats_output_path
 12339-12351  _stats_write
 22566-22576  _stimme_laenge
 22518-22532  _stimme_saubern
 22539-22563  _stimme_schon_gesagt
  9462-9478   _storage_cleanup_loop
 27576-27583  _story_for
  3873-3879   _stream_url_expiry
  3881-3886   _stream_url_ttl
 17724-17731  _streamer_persona_get
 23472-23630  _system_backup
 23639-23669  _system_backup_loop
 12888-12906  _task_auf_bot_schleife
 26321-26337  _telegram_befehlsmenue
  8505-8551   _telegram_polling_fehler
 26353-26388  _telegram_starten
  1545-1572   _telegram_ziele
 11842-11881  _test_proxy
 12264-12280  _testpush_resolve_live
 20598-20600  _text_schreiben
  8091-8099   _tg_botname
  8049-8088   _tg_ki_dialog
  9935-9945   _tg_migriert_laden
  9931-9932   _tg_migriert_pfad
  8800-8821   _tg_sprache_setzen
  9745-9755   _tg_topics_load_into_mem
  9742-9743   _tg_topics_path
  9757-9764   _tg_topics_save
 19333-19361  _titel_setzen
 19364-19385  _titel_verteilen
 11126-11136  _token_ok
  9842-9858   _topic_anlegen
  9767-9774   _topic_forget
 13297-13308  _tracking_max_duration
  4887-4901   _tracking_remove_cleanup
  4918-4930   _tracking_resume_cleanup
  1932-1955   _try_attach_file_handler
 22508-22516  _tts_cleanup
 27236-27256  _tunnel_lage
 27397-27449  _tunnel_wacht_loop
 22007-22060  _twitch_channel_status
 25365-25526  _twitch_chat_loop
 24316-24329  _twitch_clip_versuchen
 25176-25282  _twitch_eventsub_loop
  1676-1696   _upload_queue_abarbeiten
  1523-1543   _upload_queue_add
  1641-1649   _upload_queue_count
  1699-1743   _upload_queue_eintrag
  1493-1497   _upload_queue_load
  1746-1779   _upload_queue_nachher
  1483-1485   _upload_queue_path
  1626-1630   _upload_queue_remove
  1517-1521   _upload_queue_save
  1500-1515   _upload_queue_schreibbar
  1633-1639   _upload_queue_update
 10333-10357  _upload_rest_sichern
  1651-1673   _upload_window_loop
  8295-8302   _uptime_s
 13498-13507  _url_host
  3547-3645   _url_nachschlag
   928-932    _usage_record_claude
 27689-27711  _v37_pause_source
 27653-27663  _v37_restream_restart
 27666-27686  _v37_unpause_source
  8723-8767   _verbindung_verloren
  7234-7278   _viewer_sample_loop
 11265-11268  _wants_html
  8305-8319   _warn_empty_env
 27043-27168  _watchdog_loop
 24803-24811  _wchat_thank_ok
 27364-27394  _werkzeug_wacht_loop
 19605-19643  _whisper_get_model
  8396-8404   _whisper_native_section
 18646-18652  _whisper_pool
 19769-19801  _whisper_segments
 19645-19661  _whisper_stumm
 19682-19766  _whisper_transcribe
 13979-14003  _write_restream_overlay
 13941-13976  _write_restream_overlay_async
 25702-25747  _youtube_api_chat_loop
 22063-22166  _youtube_api_status
 22169-22236  _youtube_channel_status
 25750-25923  _youtube_chat_loop
 24332-24357  _youtube_clip_versuchen
 24665-24678  _youtube_restream_autoconfig
 24681-24705  _youtube_restream_autoconfig_inner
 24772-24800  _youtube_send
 22300-22341  _youtube_set_channel
 24708-24742  _yt_access_token
 25573-25632  _yt_api_nachricht
 25552-25570  _yt_bezahlt
 25638-25699  _yt_chat_lesen
 24745-24760  _yt_live_chat_id
 24768-24769  _yt_sendrate_cfg
 25529-25549  _yt_timeout
  3321-3322   _ytdlp_detect_available
  3337-3339   _ytdlp_einzeln
  3324-3335   _ytdlp_note_result
 12933-12935  _zombie_child_count
  7199-7231   _zuschauer_holen
 26870-26887  _zustand_kennzahlen
  8171-8195   about
  4800-4804   add_ai_log_entry
  5195-5289   add_recording
  4856-4879   add_tracking
  6676-6709   ai
  4367-4466   ai_chat
  4566-4576   ai_history_append
  4578-4583   ai_history_clear
  4555-4564   ai_history_load
  4540-4553   ai_rate_limit_check
  6738-6746   aireset
 19009-19028  azrael_chat
 25928-26031  brain_cmd
  3889-3894   build_recording_cmd
  4882-4885   bulk_add_trackings
  7517-7581   bulkadd
  9609-9725   check_all_trackings
  4933-4945   claim_live_transition
 17817-18578  class KickModerator
 15297-17567  class RestreamManager
  5105-5106   class _AufnahmeLockVerloren
  8659-8720   class _KickClusterSuche
 12152-12194  classify_proxy_anonymity
  6784-6981   cleanup
  5658-5664   cleanup_old_recordings
  5130-5137   clear_recording
 24360-24381  clip_moment
  7644-7720   cookies_cmd
  7723-7766   cookies_datei_cmd
  4847-4853   count_trackings_for_chat
  4787-4798   decide_preferred_recorder
  6176-6323   diag
 26202-26264  einnahmen_cmd
  4748-4764   finish_recording_attempt
  4906-4908   get_all_active_trackings
  5291-5294   get_all_recordings
  4726-4729   get_archive_entry
  2441-2446   get_cookie_health
  5361-5367   get_event_log
  4771-4785   get_last_recording_attempt
  3648-3690   get_live_status
  5372-5375   get_priority_poll_interval
  4766-4769   get_recent_recording_attempts
  5296-5299   get_recording_by_id
  4056-4085   get_redis
  5652-5656   get_storage_stats
  5411-5413   get_tiktok_status_distribution
  4947-4956   get_tracking_state
  4903-4904   get_trackings_for_group
 10421-10889  handle_recording_finished
 26313-26318  hilfe_cmd
  4634-4699   init_db
  5934-5972   live
  8897-8927   live_check_worker
  4140-4187   llm_chat
  4297-4338   llm_chat_sync
  4282-4294   llm_list_models
  5320-5353   log_event
  2058-2091   log_recording_failure
  7916-7965   logs_cmd
 28187-28466  main
  6712-6735   on_ai_media
  8042-8046   on_ai_reply
  8154-8168   on_azrael_mention
  8200-8230   on_callback
  9990-10008  on_chat_migration
  8108-8121   on_link_video
 19034-19139  oracle_handle
  7805-7808   pause_tracking
  5707-5712   profile_keyboard
  5887-5931   quelle
  7867-7913   quota
  9385-9459   reaper_loop
  5407-5409   record_tiktok_status
  6751-6781   recstatus
  4087-4095   redis_get_json
  4098-4104   redis_set_json
 26340-26350  report_cmd
 12197-12199  report_proxy_result
  2729-2771   resolve_tiktok_live_stream
  7811-7814   resume_tracking
 26391-26648  run_bot
 12785-12879  run_flask
  4807-4813   save_tiktok_check
  5109-5128   set_recording_file
  4911-4915   set_tracking_paused
 26298-26310  spenden_cmd
 10014-10025  split_and_send_video
  5797-5839   start
  4732-4746   start_recording_attempt
  6984-7022   stats
  5576-5629   stop_manual_recording
  7817-7864   stoprec
  7123-7131   summary_cmd
  7968-8039   sysres
  6325-6469   teststream
  5841-5882   tiktok
  7584-7641   topusers
  6020-6082   track
  5988-6017   track_exact
  6107-6174   tracklist
  5440-5574   trigger_manual_recording
  5035-5070   try_acquire_recording_lock
 26267-26295  unpause_cmd
  6084-6105   untrack
 26086-26199  update_cmd
```

## nc/ — öffentliche Symbole

```
__init__.py            —
aacreparatur.py        asc_lc, class KeinTonkopf, class Tonkopf, dekodiert, gepolstert, kandidaten, reparieren, tonkopf
abo.py                 room_is_abo
abwehrlage.py          auswerten, configure, crowdsec_status, crowdsec_via_lapi, cscli_bin, cscli_path, darf_journal_lesen, ssh_angriffe, sudo_hinweis
admod.py               build_allowlist
aidb.py                add_log_entry, conv_messages
antwortquote.py        befund, kurz, lage, leeren, stumme, zaehlen
arbeiterdienst.py      class Dienst, ersatz, zahl_aus_env
archive.py             add_archive_entry, andere_kopien, class BestandUnbekannt, class RegelUngueltig, compute_recording_fingerprint, configure, delete_archive_entry, dublette_loeschen, evaluate_archive_rule, finde_ohne_eintrag, get_archive_entries_paged, get_archive_entry, hat_quelle, retention_regel, run_archive_file_check, uebernehmen, unter_wurzel
archivename.py         open_unique
archiverules.py        add_archive_rule, delete_archive_rule, list_archive_rules, run_archive_rules
audio_cue.py           cue_pcm, duck_ratio, mix_chain, silence_pcm, tone_pcm
audiocue.py            aus_bestand, config, configure
audiotap.py            diagnose, melden, warum_kein_tap
aufnahmechat.py        ass, ausschnitt, beenden, beginnen, clip_beginnt, clip_cmd, clip_fertig, clip_merken, clips_nehmen, clips_offen, concat_liste, einbrennen_cmd, freigeben, geschuetzt, halten, kopf_cmd, kopf_masse, laeuft, modus, notieren, untertitel_cmd, zusammenschnitt_cmd
aufnahmefolge.py       aufnahme_geglueckt, daten_geflossen, melden_erlaubt, nach_403, nach_frueher_trennung, nach_totem_versuch, sitzung_zuende, sperre_rest, stall_grenze
aufnahmekategorie.py   kategorisiere
aufnahmesitzung.py     abdeckung, angleich_cmd, braucht_angleich, concat_cmd, concat_liste, gehoert_dazu, ist_zieldatei, join_reste, luecken, probe_cmd, sekunden, sitzung_id, teildatei, tonformat, zieldatei
auslieferung.py        schreibe, stand, text
avatarfigur.py         befehl, fehlend, figur, gueltig, lage, luecken, pfad, roh, ueberstimmt
avatarloop.py          blinzeln, einsetzen, kacheln, koerper, mund_pruefen, ruhe_seit, schleife, zeilen, zustand
azraelkontext.py       ausfall, block, fakten, letzte_erinnerung, nachricht, restream_quellen, sicher, streamer_waehlen
azraelstate.py         configure, flag, haken, personas_load, personas_path, personas_save
backupcfg.py           aktiv, lokal, lokal_dir, recordings_retain_days, retention_days, s3, s3_bucket, s3_endpoint, s3_konfiguriert, s3_zugang, sys_backup, sys_hour, sys_keep
badwords.py            banned_path, configure, fetch_ldnoobw_de, learned_path, load_banned, load_learned, save_banned, save_learned
bandbreite.py          messen
befehle.py             beschreibung, discord_nativ, discord_ueber_tg, fuer, hilfe_text, pruefen, telegram_handler
beobachtungsdienst.py  fuer_deck, grafana_jetzt, grafana_lage, grafana_unit, grund_text, installiert, prometheus_jetzt, prometheus_lage, selbstheilung_erlaubt, steuern
beobachtungslage.py    grafana, lage, prometheus
betriebslage.py        abschiedswache, bereit, bewerten, haengende_threads, sichern_beim_stopp
binresolve.py          resolve
botctx.py              class BotKontext
brainstate.py          history_for, record, stall, stream_recent
cfgnorm.py             normalize_audio, normalize_cohost, normalize_gate, normalize_highlights, normalize_quiet_hours, normalize_sendrate
cfgstore.py            aendern, class FalscheForm, get, lesen, set_, upsert
channels.py            chat_anhaengen, chat_ausduennen, chat_eintraege, configure_chat, gehoert_in_kasten, letzte_zeit, quelle_aktiv, restream_active, yt_sendrate_cfg
chatbild.py            an, beenden, lage, starten
chatfolge.py           entscheide
chatnachtrag.py        beilage_lesen, beilage_zu, eingearbeitet, ensure_schema, erledigt, fehlversuch, ist_beilage, lesen, offene, stempel, unveraendert, vormerken
claude.py              api_key, build_payload, chat_sync, fehlertext, is_retired, model, model_raw, parse_response, parse_usage, probe, resolve_model, test_key
clientip.py            echte_ip, host_ist_lokal, ist_https, ist_lokal
cohost.py              config, decide, default_config, new_state, prompt_seed, snapshot
community.py           anzeigename, configure, darf_pingen, highlight_post, highlight_share_enabled, live_ping, live_ping_enabled, note_chatter, returning_enabled, rollen_id, seen_stats
confdrift.py           config_drift, extract_defaults, log_watchlist_drift
convmap.py             messages
cookiebezug.py         anstossen, configure, faellig, gast_hilft, holen, info, intervall_s, naechster_lauf
cookieholen.py         aktualisiere, aus_browser, bereinigen, class DateiGeaendert, class KeinDesktop, configure, desktop_pruefen, hole_gastcookies, schreibe, uebernehmen, zusammenfuehren
cookies.py             abgelaufen, auswahl, configure, gesundheit, hat_login, kritisch, lade_jar, load_dict
creatoragg.py          summarize
crowdsec.py            base_url, decisions_url, explain_status, headers, parse_decisions
crypto.py              addresses, erwartete_namen, fehlende_namen, gesetzte, snapshot
ctx.py                 class Ctx, configure, get, is_configured
dashauth.py            erlaubt_offen, geschuetzt, host, lage, nur_lokal, offen_im_netz, zurueckgefallen
dbexport.py            db_export_sql, db_import_sql, export_summary, parse_header
dbgesundheit.py        messen
dbrestore.py           archive, dump_aus_archiv, einsetzen, einspielen, pruefen, vorbereiten
dbwartung.py           faellig_in, letzter_lauf, merken, stand_datei
dbwrap.py              class DatenbankUnlesbar, configure_db, datei_diagnose, db_async, db_conn, get_pool, mariadb_lage, set_pool, treiber_fehler, treiber_wunsch, vorrat_groesse, vorrat_lage, vorrat_leeren
dcspar.py              anzeige, client_optionen, puffer
ddlsafe.py             ddl, ist_schon_da
defensecfg.py          bouncer_gesetzt, bouncer_key, geo_fehler, geo_fehler_setzen, lapi_host, lapi_port, lapi_url, server_lat, server_lon
director.py            class LiveDirector, configure
discordaufnahme.py     abhilfe, an, an_alle, beschriftung, hochladen, nur_fehlende, teilen
discordlimits.py       aktuell_label, aktuell_mb, configure, describe, effective_upload_mb, gate_mb, guild_filesize_bytes, guild_limit_mb, track_grenze_je_mitglied
discordrang.py         admin_rolle, admin_rolle_traegt, ist_eigentuemer, kanal_einwand, macht_rechte, rang_einwand, rang_fuer_level, slug, xp_fuer_level, xp_zu_level
discordstate.py        invite, state_get
discordziele.py        bereich_kanal_holen, bereich_name, bereiche_an, class KeinPlatz, clip_kanal, clip_kanal_des_bereichs, clip_kanal_holen, eigene_kanaele, einsortieren, gilde_waehlen, kanal_name, loeschbar, plan, platz, umzugsmarke, umzugsmarke_lesen, ziel_kanal
donations.py           configure, fmt_eur, kurse_aus_env, parse_number, summe_eur, to_eur, unknown_count, zeile_eur
donationsdb.py         manual_rows, manual_total, parse_eur
durchreicher.py        adresse, ist, main, nutzer_aus, werkzeug, werkzeuge, zieher_cmd, zieher_umgebung, zubringer_cmd
einstellungen.py       bekannt, class Abgelehnt, db_werte, geheim, gueltiger_name, in_umgebung_laden, katalog, pruefen, schutzgrund, setzen, startbericht, uebernehmen, uebersicht, zuruecksetzen
encodeschlange.py      lage, last_frei, parallel, platz, platz_sync
envdatei.py            class EnvdateiFehler, lesen, main, setzen, wert_lesen, wert_schreiben
envnum.py              clamp_float, clamp_int, env_float, env_int, env_int_range, ziffern
eventlog.py            leeren, schreibe, stand
eventquery.py          build_query
evolution.py           analyze, build_dir, conf, configure, cycle, engineering_note, json_atomar, next_version, schnappschuesse, schnappschuesse_kappen, write_build
fehlertext.py          nach_aussen, saeubern
ffbuild.py             ff_cmd
ffdiag.py              clip_caption_escape, ffprobe_duration, redact_cmd_for_log
ffmpeg_filters.py      anzeige_groesse, avatar_kette, chat_kasten, chat_umbruch_w, chat_zeilen, drawtext_chain, studio_chain, studio_masse
ffver.py               parse_version
fifoschreiber.py       ist_fifo, schreiben, takt_weiter, wieder_oeffnen
filepayload.py         classify_downloaded, size_reject
flapguard.py           class FlapConfig, class FlapUrteil, class FlapWatch
fmt.py                 fmt_duration, fmt_size_mb, pre_table, utc_clock
forkriegel.py          class Vortritt
freeai.py              abhilfe, alive_sync, bases_status, chat, chat_stream, chat_sync, configure, diagnose, dienstmeldung, katalog_kennt, last_errors, list_models_sync, stream_haeppchen, stream_rest
gegendruck.py          abgewiesen, deckel_auto, fd_grenze_anheben, fd_lage, freigeben, lage, reservieren, reserviert, start_entscheiden, verworfen, zuruecksetzen
geocache.py            anreichern, get, groesse, leeren, put
geoip.py               ist_privat, lookup
geschuetzt.py          lage, ruhend, vermerken, verschlossen, zuruecksetzen
heapzaum.py            arenen_wunsch, deckeln, lage, rss_mb, takt_min, zurueckgeben
herkunft.py            entscheiden
highlights.py          chat_raten, check, new_state, observe, score, zustand
httpsitzung.py         schliessen, sitzung, teilen
i18n.py                aktuelle_sprache, aus_accept_language, configure, katalog, normalisieren, sprache_setzen, standard, t
inspectcache.py        parse_row, serialize
journalperm.py         may_read
kennzahlen.py          einwertig, prometheus, prozess, stand, veroeffentlichen, zeile
kiabsage.py            ist_absage, thema
kick_oauth.py          build_authorize_url, gen_pkce, gen_state, has_scope, is_expired, parse_token_response, state_gueltig, token_exchange_payload, token_refresh_payload
kickapi.py             app_token, broadcaster_id, channel_info, class PusherGeschlossen, configure, naechster_cluster, naechster_key, oauth_exchange, pusher_fehler, pusher_lage, pusher_pause, pusher_url, schliessgrund, search_category, send_message, slug, timeout_user, update_channel, user_token
kickzentrifugo.py      als_frame, antwort_fehler, class KickZentrifugoFehler, connect_cmd, fehler_code, ist_ping, kanal, lage, neue_client_id, neues_token, pause, refresh_cmd, subscribe_cmd, token_aus, ttl_aus, verbindung_body, ws_url_aus, zerlegen, zugang
kindprozess.py         alle_beenden, ausfuehren, beenden, lage, zuruecksetzen
kiwahl.py              azrael_lage, azrael_wahl, backend, beschriftung, brain_kette, deck_lage, deck_setzen, deck_wahl, deckel_befund, etikett, gesamtzeit, herkunft, herkunft_loeschen, herkunft_setzen, herkunft_von, llm_zeiten, lokal_installiert, lokal_stand, lokal_zuerst, lokales_modell, normal, provider, vorrang, wartezeit, weg_zaehlen, zeitlimit
koerper.py             antwort, art_von, class FeldFalsch, ganzzahl, ganzzahlliste, int_konverter, kein_objekt, text, textliste, zahl
kokoroarbeiter.py      main, pcm16, tempo, wav_schreiben
kokorodienst.py        an, argumente, dateien_da, engine, installiert, lage, modell_pfad, sprechen, stimmen_pfad, tempo_aus_laenge
lagebild.py            bauen, dienst_quelle, dienste, dienste_lesen, restream_lage, sendeziele
lageverlauf.py         leeren, matrix, merken
lastvorsorge.py        freie_kerne, jung, startstufe
lastzuordnung.py       befund, leeren, messen, rolle, schnappschuss, verbrauch, zuletzt, zusatz
laufstand.py           befehl, veraltet, vergleich
ledger.py              add_entry, class LedgerError, crosscheck, ensure_schema, entries, export_csv, summary, verify_chain
leitstand.py           bauen, drohnen, ereignis, ereignisse, kette, pruefung, tafeln
linkvideo.py           abklingzeit_s, an, aufraeumen, ausgabe_lesen, befehl, bildunterschrift, configure, darf, grund, holen, ist_tiktok, links, max_dauer_s, sperre, werkzeug
livecache.py           aufraeumen, aufraeumen_faellig, dauer, einflug, frisch, holen, schluessel, setzen, statistik, zaehle, zaehler_zuruecksetzen
livefolge.py           beste_url, braucht_url_nachschlag, hat_stream_url, last_dehnung, live_gesehen, offline_bestaetigt, poll_abstand, ruhezeit
livemeldung.py         live_an, live_aus
logfilters.py          configure_logfilters
loginpage.py           login_page
logsafe.py             fuer_log, redact_cookie_zeilen, redact_pull_urls, redact_stream_urls, url_ohne_zugang
logschleuse.py         class Schleuse, einreihen, entkoppeln, nachziehen, schwaerzen, stoppen, synchrone_handler, verloren, wartend, zuruecksetzen
looplag.py             bremser, erfassen, lage, spaeher_starten, stelle_aus_rahmen, takt, zuruecksetzen
loyalty.py             award_chat, award_return, configure, enabled, leaderboard, rank_for, status
mariadbumzug.py        class UmzugAbgebrochen, env_setzen, geoeffnet_von, in_benutzung, quelle_zaehlen, umziehen, vergleichen, ziel_zaehlen
marketing.py           ai_flavor, class MarketingConfig, class MarketingState, compose, config, configure, default_targets, enabled, has_content, next_due_ts, post_discord, post_telegram, publish, should_post, state, state_save, variants
mcpdienste.py          class Abgelehnt, class BestandUnbekannt, class Unbekannt, export, lage, liste, llama_adresse, loeschen, speichern, testen, webui
meldetakt.py           erfolg, gestoert, melden, zuruecksetzen, zusatz
memeklip.py            class Fenster, frage, lies_urteil, soll_clippen
modheuristics.py       caps_ratio, count_links, count_mentions, escalation_minutes, escalation_step, flood_reason, is_caps_spam, is_exempt, kick_roles, prune_history, prune_infractions, resolve_exempt, stateless_reason, twitch_roles
modki.py               frage, lies_klassifikation, lies_schimpfwoerter
modstats.py            ist_moderation, plattform, quellen, sql_bedingung, verdichte, zaehlt
mundpegel.py           class Pegel, class Signalton, entscheiden, glaetten, huellkurve, juengste, modus, stufe, text_lage, text_takte, versatz_s
netstat.py             sum_bytes, throughput_kbps
netzbild.py            bauen
news.py                absaetze, aktive_agenten, azrael_creator_take, build_items, class NewsConfig, class NewsState, collect_facts, config, configure, creator_activity, creator_dossier_generate, creator_facts_line, enabled, generate, item_id, merge, output_path, phrase, phrase_impl, read_items, render_json, should_generate, state, state_save, write_items
notes.py               add_annotation, delete_annotation, set_recording_note, set_tracking_notes, toggle_bookmark
oauthpage.py           kick, twitch
oauthredirect.py       configure, public_base_url, redirect_env, redirect_public, redirect_source, redirect_uri
oeffentlichestats.py   configure, public_stats
outcomes.py            get_outcome_breakdown
overlaybrowser.py      browser_cmd, class Dauerbrowser, class OverlayBrowserFehler, class SeiteNichtErreichbar, fifo_schreiben, gruppe_befund, lage, png_vollstaendig, teilen
overlaytext.py         alert_fuer, configure, follow_zeile, gehoert_zu, latest_popularity, ov_atomic_write, ov_bar, ov_oneline, overlay_src_ok, overlay_url, quelle_zeile, reaktion_fuer, ziele
parakeetarbeiter.py    fenster, main, stuecke
parakeetdienst.py      an, anzeige, argumente, engine, folge, installiert, lage, messen, threads, transkribieren, zeitlimit
pausenbild.py          art, class BildUngueltig, configure, datei, eigenes, entfernen, lage, masse, ordner, speichern, waehlen
persona.py             —
piper_voices.py        available, bin_pfad, configure, data_dir, list_voices, resolve, resolve_model_path, roots, voice_dirs, voice_roots
piperarbeiter.py       main
piperdienst.py         an, beenden, lage, sprechen
plattformlage.py       abhilfe, befunde, erfolg, fehler, leeren
preflight.py           configure
procdiag.py            dump_all_threads, prune_stall_dumps, zombie_child_count
profildetail.py        datum, felder, kennzahlen, kontotyp, verlauf
proxyutil.py           class ProxyHealth, configure_proxy_select, configure_proxyhealth, configure_router, get_random_proxy, proxy_pool, record_proxy, tunnel_effective, tunnel_state
prueflage.py           fuer_healthz, lage, merken, runde_gelaufen, uebersicht, vergessen
pruefschlange.py       erledigt, mit_frist, vorgemerkt, vormerken, zuruecksetzen
qrsvg.py               qr_svg
quellprobe.py          empfehlung, form, kurz, main, maske, messen, probe_durchreicher, probe_ffprobe, probe_html, probe_ytdlp, ttl
quellstat.py           lage, zaehlen, zuruecksetzen
raumkennung.py         grund, gueltig
raumsperre.py          deuten, faellig, lage, merken, snapshot, text, vergessen
reccmd.py              build_recording_cmd, configure
recdb.py               configure, find_recordings_by_fingerprint, get_all_checks, get_all_recordings, get_annotations_for_recording, get_bookmarked_recordings, get_manual_recordings, get_or_compute_inspect_sync, get_recent_recording_attempts, get_recording_by_id, get_recording_note, get_trash_recordings, restore_recording, soft_delete_recording, update_recording_fingerprint
recdiag.py             class RateConfig, class RateSpur, disconnect_analysis, url_refresh_stats
replygate.py           allow, default_config
resolvergrund.py       http_grund, quelle_lage, quelle_laut, text
restream_guard.py      abhilfe, class GuardConfig, class RestreamGuard, class RestreamState, class TargetState, classify
restream_stability.py  budget_after_run, budget_exhausted, class ReconnectPolicy, class StallVerdict, expired_delay, expired_is_spinning, expired_streak, is_codec_failure, looks_like_network_failure, reconnect_delay, stall_verdict
restream_targets.py    active_targets, build_output_args, configure, multistream_targets, single_output_args
restream_testpush.py   build_cmd, class GuardDecision, class ResolvedTarget, class TestPushConfig, classify_result, fingerprint, guard, resolve_target
restream_util.py       betroffene_ziele, ein_start_je_ziel, fenstergroesse, freigeben, http_url, looks_like_source_expired, normalize_ingest, slot_belegt, startend, url_host
restreamcfg.py         active_platforms, aktiv, bruecke, bruecke_luecke, bruecke_offline, chat_src_ok, dauersendung, discord_invite, enabled, ingest, key_gesetzt, kick_channel_url, overlay, pause_avatar, pause_titel, stall_timeout, verify, verify_karenz, verify_misses, verify_takt, yt_oauth_configured, ziel
restreamcmd.py         avatar_setzen, build, chat_kasten, configure, drossel_avatar_aus, drossel_bitrate, drossel_canvas, drossel_fps, drossel_preset, drossel_zusatz, fueller, quell_eingang, schriftart, zubringer
restreamgesundheit.py  blind_markieren, frische_tee_fehler, marke_setzen
restreamliste.py       abgleichen, an, ausschliessen, zulassen
restreamstate.py       fueller_neu, guard, haken, laufende, layout_mode, mgr, pause_an, pause_aus, pausiert
restrend.py            rising_trend
retention.py           drinnen, loeschen, scan, treffer
revenue.py             is_revenue_platform, normalisieren, sql_in, tiktok_geschenk
schema.py              anlegen, create_schema, index_sicher, kollation_angleichen, modultabellen, parameter, spalten_nachziehen
schemastand.py         lege_an, lies, pruefe, schreibe, streng
schleifenlage.py       fehler, lage, neu
schnappschuss.py       class Schnappschuss
schriftzeichen.py      emoji_hinweis, emoji_pakete_fehlen, schrift_von, tabelle, vermutlich_unzeichenbar, vorbereiten, zeichenbar
scoring.py             build_report, compute_quality_score
scraper.py             class TikTokScraper, configure_scraper
sendebruecke.py        ausnahme_text, class Bruecke, class TsUmschreiber, ist_keyframe, pat_pmt_pid, pes_zeit, pid, pmt_stroeme, pmt_urteil, video_pid, weiche_grund
sendelage.py           bauen
sendrate.py            allow, default_config, new_state, snapshot
shield.py              —
sicherpfad.py          sicher_join, sicherer_name, unter
sicherungspruefung.py  archiv_lesbar, class DumpFehler, dump_vollstaendig, mysqldump, pruefen, schwaerzen
sitzungsschluessel.py  laden, pin_schluessel
speicherpflege.py      abgelaufene_weg, alte_stempel_weg, groessen
spendeninfo.py         krypto, paypal, paypal_url, stand, text
spendenziel.py         eingang, fenster_start, ist_monatlich, stand, summe, zeitraum, ziel_eur
sqldialekt.py          bei_konflikt
sqlguard.py            abbruch_nach, check_readonly, frist_ueberschritten, frist_unbekannt, mariadb_mit_frist, normalize, with_limit
sqlutil.py             zeitfenster_literal
stats.py               aufnahmen_je_tag, configure_stats, get_activity_pulse, get_lives_heatmap, get_per_user_stats, get_recordings_heatmap, get_stats, get_tiktok_status_distribution, invalidate_stats_cache, trefferquote
storage.py             class BestandUnbekannt, cleanup, forecast, notfall_raeumen, stats
story.py               class StoryMemory, configure
streamsel.py           extract_urls_from_streamurl_node, find_stream_urls, is_hevc, select_stream_from_data_section
suche.py               universal_search
sysload.py             classify_load, parse_meminfo, parse_ps
sysrun.py              run_priv
systemprobe.py         active_recorder, ai_alive, ai_calls_total, cache_leeren, cached_probe, configure, cpu_load_snapshot, disk_pct, recorder_pref, recordings_dir, redis_alive, redis_url, redis_version
tagesbericht.py        bauen, configure
telegramfehler.py      dashboard_umzug, dauer_text, ersatz, grund, ist_fehler, ist_telegram_chat, migration_plan, migriert_erlaubt, nur_telegram, standardgruppe, start_endgueltig, start_pause, starten, text, zuruecksetzen
textmore.py            configure_banned_cap, pre_nachrichten, split_for_telegram
textutil.py            clean_username, fmt_number, is_valid_tiktok_username, safe, short
tgantwort.py           angesprochen, echte_antwort, entscheiden, frage_ohne_namen, gemerkt, ist_brain_antwort, ist_ki_antwort, merken, ohne_brain_kopf, ohne_fuss
tgmarkdown.py          html_zu_md, teilen
tiktokcheck.py         account_exists, configure
tiktokheaders.py       configure
titelplan.py           abstand, class Plan, gewaehlt, wiederholen
tonspur.py             class Fehlschlag, garantie, garantie_cmd, hat_ton, hat_tonspur, ist_tonlos_fehler, nachruest_cmd, pruef_cmd, pruefen, sichern, stille_eingabe
trackingdb.py          add_tracking_tag, bulk_add_trackings, ci_key, claim_transition, configure, empfaenger, get_all_active_trackings, get_all_tags_with_counts, get_priority_poll_interval, get_state, get_tags_for_tracking, get_tracking_priority, get_trackings_for_group, remove_tracking, remove_tracking_tag, resolve_tracked_user, set_tracking_paused, set_tracking_priority
tunnelwacht.py         lage, meldung, probe, probe_cmd
twitchoauth.py         access_token, authorize_url, configure, create_clip, exchange_code, forget, login_name, search_category, status, timeout_user, update_channel
updater.py             ausfuehrbar_im_archiv, build_plan, check, class Plan, class UpdaterConfig, commit_zip_url, configure, describe, download_zip, is_protected, job_state, list_backups, local_head, local_state, normalize, rechte_angleichen, remote_head, repo_url, rollback, run_update, settings, sha256_bytes, sha256_file, short_sha, start_update, strip_archive_root, zip_url
uploadschlange.py      angekommen, beiseite, class SchlangeUnlesbar, faellig, gleicher, lesen, nach_versuch, pause_s
usage.py               configure, estimate_tokens, flush, record, snapshot
util.py                datei_in
version.py             build_stamp, changelog, current, latest, summary_line
videoteil.py           configure, dauer, dauer_aus_kopf, in_arbeit, ist_kaputter_container, ist_rest, kopier_teilen, messen, neu_kodieren, platz_reicht, reparieren, teile, teile_entfernen, ton_fehler, wegwerfen, zeitstempel_richten, zu_gross
webserver.py           bindung, eigene_url, intern_basis, ist_loopback, schema, threads, tls_lage, waehle
werkzeugpfad.py        alter_tage, befund, lage, nachahmen_aus, pruefen, voranstellen
whispercfg.py          bedarf_mb, benutzt, entladen_wenn_leer, frei_mb, gebrauch, geladen, leerlauf_s, name, rss_hinweis, verfuegbar, waehle, wechsel_pruefen
youtube_api.py         active_broadcast_params, ban_payload, list_params, merge_video_snippet, parse_broadcast_id, parse_error, parse_messages, parse_video_snippet, video_list_params, video_update_body
ytchatstrom.py         abfragen, abstand_s, an, bis_kontingent_frei, class Kontingent, class StromFehler, class Wahl, class Zerleger, dauer_text, lesen, pause_s, pazifik_tag, stille_s, strom_params, tageskontingent, takt_max_s, warte_s
ytdlparbeiter.py       main
ytdlpdienst.py         alle_beenden, anzahl, ausfuehren, laeufe_max, lage
ytdlpurl.py            nur_frische, urls_aus_json
ytoauth.py             access_token, authorize_url, configure, exchange_code, forget, invalidate_access, revoke, set_channel, status, upload_clip
zeitglaetter.py        ausdruck, bsf_args, filter_text, verfuegbar
zuschauer.py           jetzt_je, leeren, merken, summe, takt_s, verlauf
```

## brain/ — öffentliche Symbole

```
__init__.py            class Brain, get_brain
agents.py              class Agent, class AgentManager, class AnalyticsAgent, class AntwortAgent, class DatabaseAgent, class DiskAgent, class GrafanaAgent, class HealthAgent, class LastAgent, class LearningAgent, class PlattformAgent, class PrometheusAgent, class ProxyHealthAgent, class RecordingAgent, class RecoveryAgent, class RestreamSentinelAgent, class ScoutAgent, class SentinelAgent, class SwapAgent, class ToxicityAgent, class UptimeAgent
knowledge.py           class KnowledgeGraph
llm.py                 class BudgetExhausted, class LLMRuntime, ohne_denkblock
memory.py              class Memory
report.py              weekly
router.py              class Task, class TaskRouter, class Unhandled
rules.py               class Rule, class RulesEngine
scheduler.py           class Scheduler, frische_intervalle
semantic.py            class SemanticMemory
state.py               class Entity, class StateMachine
test_bughunt.py        db_conn, main
test_m1.py             main
test_m3.py             main
test_m4.py             main
test_m5.py             main
test_m6.py             class LlamaCppMock, main
test_m7.py             db_conn, main
```
