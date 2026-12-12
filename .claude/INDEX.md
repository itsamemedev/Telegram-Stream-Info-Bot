# NIGHTCRAWLER — Navigationskarte

Erzeugt von `python tools/ncpatch.py map`. Nach jeder Änderung an
Routen, Slash-Commands oder Top-Level-Funktionen neu erzeugen.
Zahlen sind Zeilennummern für `ncpatch show` / `ncpatch sym`.

## Flask-Routen in bot.py (34)

```
 11606  GET              /                                                dashboard
 13124  GET              /api/abo/status                                  api_abo_status
 13105  DELETE           /api/annotations/<int:aid>                       api_annotation_delete
 12223  GET              /api/automation/status                           api_automation_status
 12245  POST             /api/automation/toggle                           api_automation_toggle
 22395  GET              /api/channel/categories                          api_channel_categories
 22401  POST             /api/channel/set                                 api_channel_set
 22248  GET              /api/channels/status                             api_channels_status
 21950  GET/DELETE       /api/clip/<fn>                                   api_clip_file
 21933  GET              /api/clips                                       api_clips
 21979  POST/DELETE      /api/clips/clear                                 api_clips_clear
 21879  GET              /api/debug/threads                               api_debug_threads
 13110  GET              /api/events                                      api_events
 12601  GET              /api/events/stream                               api_events_stream
 12460  GET              /api/health                                      api_health
 21910  POST             /api/highlights/config                           api_highlights_config
 11536  POST             /api/login                                       dashboard_login_submit
 13342  GET/POST         /api/notifications/quiet-hours                   api_quiet_hours
 12530  GET              /api/notify/status                               api_notify_status
 12541  POST             /api/notify/test                                 api_notify_test
 13178  GET              /api/proxy/heatmap                               api_proxy_heatmap
 13155  GET              /api/proxy/trend                                 api_proxy_trend
 21997  GET              /api/tts/<fn>                                    api_tts_file
 22822  GET              /api/upload_window                               api_upload_window
 12703  GET              /archive/<int:eid>/download                      archive_download
 12729  GET              /download/<int:recording_id>                     download
 12662  GET              /health                                          health
 21748  GET              /healthz                                         healthz
 11527  GET              /login                                           dashboard_login_page
 11561  GET              /logout                                          dashboard_logout
 11568  GET              /manifest.webmanifest                            pwa_manifest
 22803  GET              /overlay                                         overlay_page
 11592  GET              /pwa-icon-<variant>.png                          pwa_icon
 11578  GET              /sw.js                                           pwa_service_worker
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
  2923  /about                  Ueber diesen Bot
  1316  /ai                     
  2923  /aireset                KI-Kontext zuruecksetzen
  1814  /ask                    
  1449  /assign_role            
  1516  /ban                    
  2879  /botstats               
  2923  /brain                  Brain-Lage: Regeln, Agenten, Empfehlungen
  2923  /bulkadd                Mehrere User auf einmal tracken · a b c
  2923  /cleanup                Alte Aufnahmen aufraeumen
  2175  /clearwarns             
  2837  /clip                   
  2822  /clipoftheweek          
  1962  /clips                  
  2923  /cookies                Cookie-Status — mit 'holen' selbst beziehen · [holen]
  1390  /create_category        
  1343  /create_channel         
  1434  /create_group           
  1405  /create_role            
  1367  /create_voice           
  1688  /daily                  
  2923  /diag                   Vollstaendige Diagnose
  2923  /einnahmen              Einnahmen und Spenden
  1852  /event                  
  1893  /events                 
  2031  /follow                 
  2011  /help                   
  1499  /kick                   
  1660  /leaderboard            
  2923  /live                   Live-Status sofort pruefen · @user
  1949  /livenow                
  2923  /logs                   Letzte Fehler aus dem Log
  2923  /pause                  Tracking pausieren · @user
  1985  /post_test              
  1772  /profile                
  1551  /purge                  
  2923  /quelle                 Stream-Quellen eines Live-Nutzers messen (alle Wege, ffprobe
  2923  /quota                  Speicher-Quota
  1647  /rank                   
  1937  /recstatus              
  1463  /remove_role            
  2923  /report                 Azrael-Sentinel-Wochenreport
  1329  /restream_status        
  2923  /resume                 Tracking fortsetzen · @user
  1477  /set_channel_perms      
  1611  /setup_community        
  1628  /setup_targets          
  1923  /spenden                
  2072  /stats                  
  1288  /status                 
  2923  /stoprec                Laufende Aufnahme sauber beenden · @user
  2206  /streaminfo             
  2923  /summary                Tageszusammenfassung
  2923  /sysres                 System-Ressourcen
  2923  /teststream             Recorder-Selbsttest · @user
  2923  /tiktok                 Profil-Analyse eines TikTok-Accounts · ‹name›
  1530  /timeout                
  2097  /topstreamers           
  2923  /topusers               Top-Streamer nach Aufnahmen
  1188  /track                  
  2923  /track_exact            Exakten Usernamen tracken (ohne Korrektur) · ‹name›
  1301  /tracklist              
  2047  /unfollow               
  2923  /unpause                Auto-pausierte Quelle wieder aktivieren · @user
  1241  /untrack                
  2120  /warn                   
  2155  /warnings               
```

## Discord-Events in discordbot.py (4)

```
  3027  on_member_join
  2984  on_message
  2944  on_raw_reaction_add
  3064  on_ready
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

## Top-Level-Symbole in discordbot.py (75 Funktionen)

```
  2318-2369   _award_xp
  1565-1581   _bereiche_bericht
   562-573    _clip_kopieren
  2534-2563   _clip_week_leader
  2587-2598   _clipoftheweek_loop
   673-726    _clips_einsortieren
  3183-3247   _community_events_loop
   364-373    _dc_abbruch_melden
  2288-2294   _dc_bereit
  2245-2267   _dc_client
   347-361    _dc_fehlerart
  2270-2279   _dc_offen
  2297-2309   _dc_warten
  3287-3322   _disc_automod_check
   480-485    _disc_sprache_setzen
  2372-2420   _discord_ai_automod
   898-940    _discord_automod
  2423-2443   _discord_azrael_reply
  2738-3140   _discord_run_once
   254-331    _discord_start
  1030-1042   _eingabe_satz
   376-430    _ensure_discord_invite
  3146-3180   _ensure_error_channel
   509-522    _ensure_rank_roles
  1151-1165   _ensure_team_roles
  3250-3280   _error_channel_loop
   957-971    _follow_erlaubt
   616-620    _getrackte_nutzer
   950-954    _guard
   831-895    _handle_voice_ai
   488-506    _is_admin
   588-613    _link_video
  2488-2496   _liveboard_loop
   974-976    _name_ungueltig
  1045-1079   _on_level_up
   754-755    _par_chat_id
  2566-2584   _post_clip_of_week
  2499-2517   _post_weekly_digest
   525-551    _provision_base_channels
   995-1015   _rang_pruefen
   979-992    _rang_satz
  1929-2019   _reg_betrieb
  1584-1677   _reg_community_setup
  1680-1761   _reg_daily_profil
  1844-1916   _reg_events
  2022-2061   _reg_folgen
  1807-1841   _reg_frage
  1275-1331   _reg_info
  1491-1562   _reg_moderation
  1764-1804   _reg_profil
  1425-1488   _reg_rollen
  1334-1422   _reg_server
  1919-1926   _reg_spenden
  2064-2108   _reg_streamer
  2192-2242   _reg_system
  1179-1272   _reg_tracking
  2111-2189   _reg_verwarnungen
  1114-1148   _run_tg_handler
   817-828    _shim_chat_id
  2696-2725   _stern_an_telegram
  2728-2735   _stern_anspruch_zurueck
  2601-2693   _stern_highlight
   171-233    _uebernehmen
   576-585    _umzugsmarken
  2452-2485   _update_liveboard
  1018-1027   _vergabe_pruefen
   803-814    _voice_dauer
   774-781    _voice_max_s
   784-800    _voice_zulassen
  2520-2531   _weekly_digest_loop
   554-559    _ziel_guild
   623-670    _ziele_abgleichen
   735-751    _ziele_sync_loop
   729-732    _ziele_takt_min
   236-239    starte
```

## Top-Level-Symbole in bot.py (626 Funktionen, 4 Klassen)

```
 27963-27985  _abbruch_datenbank_unlesbar
  2977-2978   _abo_key
  2998-3016   _abo_probe_dump
 28087-28103  _abschied_wachen
 28106-28124  _abschluss
 17759-17766  _ad_allowlist
 18922-18928  _agent_for
 18931-18947  _ai_telemetry
 19590-19608  _alert
 23243-23293  _alert_monitor_loop
 20327-20384  _alte_beilagen_einsammeln
 23680-23742  _announce_loop
  3929-3939   _anthropic_key
  3942-3944   _anthropic_model
 11034-11037  _arg_int
  2969-2974   _as_dict
 27649-27658  _async_exc_handler
 19811-19833  _audio_tap_cmd
 20896-20955  _audio_tap_melden
 19847-19871  _audio_tap_sammler
 24015-24064  _aufnahme_an_server
 10368-10405  _aufnahme_beim_stopp_sichern
 20269-20290  _aufnahme_chat_ausklang
 20253-20266  _aufnahme_chat_beginnen
 20412-20433  _aufnahme_chat_dienst
 20637-20709  _aufnahme_chat_einarbeiten
 20248-20250  _aufnahme_chat_modus
 20436-20485  _aufnahme_chat_nachtrag
 20293-20324  _aufnahme_chat_vormerken
 20403-20409  _aufnahme_chat_wecken
 26765-26767  _aufnahme_deckel
 20488-20514  _aufnahme_fertigmachen
 23929-23998  _aufnahme_nach_discord
 10408-10426  _aufnahme_platz_frei
 10293-10338  _aufnahme_verteilen
 28051-28071  _aufnahmen_abschliessen
 27988-28048  _aufraeumen
 24946-24955  _auszeit_gescheitert
 11326-11395  _auth_cookie
 11280-11322  _auth_guard
  2197-2202   _auto_on
 21611-21637  _auto_restream_loop
 15035-15068  _avatar_figur_anwenden
 14670-14683  _avatar_figur_melden
 14997-15032  _avatar_figur_tauschen
 14625-14667  _avatar_frames_laden
 14686-14724  _avatar_mund_laden
 14727-14743  _avatar_mundlage
  1312-1329   _avatar_pfade
 14746-14760  _avatar_satz_fehlt
 14763-14823  _avatar_satz_laden
 24929-24932  _azrael_angesprochen
 17809-17822  _azrael_brain_kontext
 25068-25088  _azrael_broadcast_reply
 24880-24911  _azrael_chat_reply
 24852-24877  _azrael_chat_should_reply
 24996-24998  _azrael_gate_cfg
  4475-4491   _azrael_ki
 18950-18964  _azrael_live_state
  4494-4517   _azrael_lokal
 24935-24940  _azrael_nur_lesend
 22689-22703  _azrael_overlay_state
 19006-19014  _azrael_persona_kern
 19469-19526  _azrael_proactive_loop
 24914-24926  _azrael_quote
 18770-18826  _azrael_reaction_to_chats
 25001-25008  _azrael_reply_all_chats
  4520-4535   _azrael_schweigt_melden
 24839-24849  _azrael_self_names
 25036-25065  _azrael_send_to
 14586-14622  _azrael_spricht
 15197-15210  _azrael_stimme_stumm
 18970-19003  _azrael_system
 23377-23380  _backup_active
 23458-23471  _backup_loop
  5740-5763   _betreiber_pruefen
 26854-26858  _betrieb
 27722-27731  _brain_crowdsec_snap
 27890-27893  _brain_db_health
 26051-26091  _brain_fragen
 23164-23173  _brain_growth_loop
 11735-11762  _brain_growth_snapshot
  2888-2922   _brain_hint_delay
 27794-27829  _brain_moderation_snap
  7083-7111   _brain_notify
 27896-27918  _brain_recording_snap
 27734-27791  _brain_restream_health
 27921-27934  _brain_tiktok_status_snap
 12576-12597  _browser_push
 15278-15282  _build_restream_cmd
  5766-5793   _can_stop_tracking
  2308-2330   _capture_set_cookies
 13208-13211  _cfg_get
 13214-13216  _cfg_set
 22352-22391  _channel_set_all
 13651-13654  _chat_connected
 13657-13673  _chat_disconnected
 20397-20400  _chat_einarbeiten_async
 19200-19220  _chat_hype
  9784-9814   _chat_is_forum
 24958-24990  _chat_ki_einstufen
 20217-20242  _chat_listener_abbauen
 19223-19235  _chat_meme_pruefen
  9956-9991   _chat_migriert
  9994-9995   _chat_migriert_async
 13687-13689  _chat_sanitize
 13636-13648  _chat_stat
  4347-4359   _check_ai_models_sync
 11930-11973  _classify_pool_anonymity
   936-958    _claude_chat_sync_metered
 11079-11085  _client_ip
 24481-24495  _clip_chat_ass
 23826-23872  _clip_prune
 23875-23885  _clip_recfile_for
 24392-24469  _clip_schneiden
 24498-24504  _clip_should_velocity
 24067-24153  _clip_to_discord
 20598-20603  _clips_abwarten
  4129-4138   _close_ai_session
 25119-25134  _cohost_broadcast
 25104-25105  _cohost_cfg
 25161-25173  _cohost_fire_highlight
 25108-25116  _cohost_gate
 25137-25158  _cohost_highlight
  7461-7522   _cookie_alarm_loop
  2398-2399   _cookie_autofetch_info
  2382-2386   _cookie_autorefresh_info
 27319-27341  _cookie_bezug_loop
 27344-27369  _cookie_bezug_runde
  2285-2289   _cookie_header
 11088-11093  _cookie_sicher
  2411-2425   _cookies_selbst_holen
  4625-4627   _create_index_safe
  7347-7374   _daily_summary_loop
  3455-3480   _darf_ytdlp_nachschlagen
 12744-12765  _dashboard_adresse
 11108-11112  _dashboard_hostnamen
  1594-1624   _dashboard_trackings_umziehen
 24472-24478  _datei_weg
 23217-23240  _db_maintenance_loop
  7297-7344   _db_vacuum_loop
 12768-12777  _deck_intern_url
 17782-17806  _detect_foreign_ad
  1875-1886   _diag_path_owner
 19290-19335  _director_finalize
 20886-20893  _director_for
 19239-19287  _director_mark
 24305-24308  _disc_state_get
 24311-24318  _disc_state_set
 24001-24012  _discord_aufnahme_gilden
 23145-23154  _discord_bot_starten
 23108-23119  _discord_einladung_merken
 23157-23161  _discord_invite
 23122-23142  _discord_kontext
 24266-24302  _discord_live_thread
 19529-19541  _discord_notify
 23080-23105  _discord_ops_alert
 24164-24262  _discord_post_user
 23745-23751  _discord_stop
  7377-7458   _disk_alarm_loop
 27190-27241  _disk_autoclean
 27505-27518  _disk_guard_loop
 14565-14572  _drossel_hoeher
 14561-14562  _drossel_stufe
 14575-14583  _drossel_zuruecksetzen
 12946-12948  _dump_all_threads
 26861-26875  _einstellungen_startzeile
  2457-2538   _ensure_cookie_file_netscape
  9885-9888   _ensure_notify_topic
 12080-12117  _ensure_proxy_ready
  9824-9847   _ensure_topic
   779-781    _env_int
   784-786    _env_int_range
 19574-19587  _event_webhook
 13434-13447  _evolution_loop
  6489-6523   _extract_file_payload
  1576-1591   _fanout_ziele
 28127-28192  _fatal_vom_botteil
 26770-26785  _fd_grenze_anheben
  5308-5318   _fehler_text
 11025-11031  _feld_falsch_handler
 11829-11847  _fetch_proxy_list
 20186-20214  _fetch_tiktok_room_id
   864-867    _ff_cmd
 20611-20634  _ffprobe_masse
 14489-14505  _fifo_schreiber_wecken
 14277-14282  _find_chromium
  3850-3852   _find_external_recorder
  2601-2603   _find_stream_urls
 13257-13282  _fire_webhooks
  8415-8425   _fork_safe
   969-982    _freeai_chat_sync_metered
  4117-4126   _get_ai_session
  8243-8283   _get_live_info
  3298-3305   _get_resolve_semaphore
  8956-9391   _handle_single_tracking
 26974-26976  _hb
 26979-26996  _hb_while
 21864-21875  _healthz_fuer_aufrufer
 27020-27048  _heap_zurueckgeben
 11399-11416  _herkunft_guard
 13701-13703  _highlight_cfg
 13706-13735  _highlight_observe
 12780-12790  _htmlov_basis_url
 14349-14357  _htmlov_bild_schreiben
 14318-14346  _htmlov_dauerbrowser
 14297-14315  _htmlov_screenshot_cmd
 14285-14294  _htmlov_url
 19873-19883  _httpx_proxy
 13290-13302  _in_quiet_hours
 27949-27960  _init_db_oder_abbruch
 28806-28837  _install_fast_eventloop
 10919-10973  _install_fast_json
 12951-12967  _install_faulthandler
 21657-21666  _intel_ensure_schema
 21709-21744  _intel_index_loop
 21678-21693  _intel_index_one
 21669-21675  _intel_semantic
  5718-5738   _is_authorized
  8782-8803   _is_dead
  2097-2104   _is_process_running
  7113-7120   _is_quiet_hours
  1465-1474   _is_upload_window
  5140-5155   _iso
 11096-11105  _ist_lokal
 11008-11021  _json_error_handler
  5975-5986   _kein_handle_text
  4191-4210   _ki_nach_deckwahl
  4268-4277   _ki_rueckfall_melden
  8657-8664   _kick_cluster_gefunden
  8592-8654   _kick_cluster_weiter
  7162-7204   _kick_follower_count
  7146-7149   _kick_slug
  8562-8589   _kick_ws_pause
 27937-27946  _kickmod_boot
 11465-11482  _koerper_guard
 22587-22598  _kokoro_melden
 22601-22615  _kokoro_sagen
 27285-27288  _lagebild_discord_aufnahme
 27298-27302  _lagebild_kick_chat
 27291-27295  _lagebild_overlay
 27305-27307  _lagebild_spendenziel
 27272-27282  _lagebild_upload
 13319-13321  _latest_popularity
  2031-2040   _laufstand
 27460-27502  _laufstand_loop
 26898-26936  _leistung_erheben
  8132-8159   _link_video_senden
  8943-8954   _live_check_frist_melden
  3032-3045   _live_ohne_stream
 21294-21343  _live_react_loop
 20958-21280  _live_react_worker
  3698-3812   _live_status_aufloesen
 18829-18840  _live_transcript_push
 21282-21292  _live_users
 19396-19466  _living_title_loop
 23383-23455  _local_backup_scan
  5074-5103   _lock_update
 10990-11004  _log_5xx
 26939-26971  _log_schleuse_pruefen
   854-861    _log_sicher
 15290-15302  _looks_like_codec_err
 15285-15287  _looks_like_source_expired
  8501-8510   _loop_erholt
  8467-8498   _loop_fehler
 12970-12979  _loop_heartbeat
 26676-26709  _loop_lag_monitor
 26723-26743  _loop_stockung_melden
 26746-26756  _loop_takt_starten
 12982-13055  _loop_watchdog_thread
 18706-18723  _loyalty_add
 18697-18703  _loyalty_get
 18726-18734  _loyalty_top
  5419-5438   _manual_status
  8805-8806   _mark_dead
 12300-12316  _marketing_loop
 25015-25033  _maybe_handle_command
 27604-27628  _maybe_hype_clip
 23795-23823  _meme_klassifizieren
 20517-20519  _meme_reel_an
 20522-20595  _meme_zusammenschnitt
  4612-4617   _migrate_columns
 25303-25314  _mod_is_exempt
 25317-25322  _mod_warn_first
 25325-25328  _mod_warn_text
 13476-13495  _modlog
 13459-13473  _modlog_schreiben
  1120-1122   _multistream_targets
  3483-3519   _nachschlag_ytdlp
  8428-8429   _nc_create_subprocess_exec
  8432-8433   _nc_create_subprocess_shell
 12414-12431  _news_loop
 13518-13520  _normalize_ingest
  2819-2836   _note_check_duration
  9879-9882   _notify_topic_name
  4213-4218   _nur_free
  4221-4225   _nur_free_sync
  4228-4265   _nur_lokal_sync
  3023-3029   _offline_ergebnis
  3522-3545   _ohne_url_melden
 18855-18863  _oracle_memories
 19150-19184  _oracle_memorize
 18866-18879  _oracle_persona
 18848-18852  _oracle_recent_text
 13924-13925  _ov_atomic_write
 13915-13917  _ov_bar
 17687-17699  _ov_clip_text
 13920-13921  _ov_oneline
 14014-14075  _overlay_kanalweit
 22738-22796  _overlay_push
 14231-14274  _overlay_render_size
 14078-14105  _overlay_sendebild_schreiben
 13587-13591  _overlay_session_reset
 22705-22707  _overlay_src_ok
 13934-13946  _overlay_takt
 17769-17779  _own_invites
 19672-19687  _parakeet_melden
 14226-14228  _parse_size
 15262-15271  _pause_avatar_feeder
  7777-7810   _pause_resume_cmd
  2336-2380   _persist_refreshed_cookies
  2239-2271   _pick_checked_pull_proxy
 11162-11177  _pin_auth_value
 11269-11270  _pin_clear_fail
 11233-11236  _pin_global_gesperrt
 11183-11194  _pin_hmac_schluessel
 11239-11246  _pin_locked
 11249-11266  _pin_note_fail
 11197-11221  _pin_ok
 22489-22514  _piper_pick_model
 22618-22683  _piper_say
 13219-13254  _post_json_threaded
 14205-14223  _probe_video_size
  2125-2142   _proc_is_recorder
 12049-12077  _proxy_pool_refresh_loop
  2205-2236   _proxy_report_recording
  9530-9614   _pruef_runde
  9489-9527   _pruefstand_melden
 26805-26816  _pruefung_verworfen
 12936-12938  _prune_stall_dumps
  2402-2408   _pull_proxy_still
 19545-19571  _push_notify
 11485-11487  _pwa_dir
 11898-11915  _quick_validate_proxy
 13285-13287  _quiet_hours_config
 11428-11461  _rate_guard
  3048-3076   _raumsperre_fragen
 18667-18673  _react_warn
  8330-8369   _reap_proc
 11115-11131  _rebinding_melden
 10223-10290  _rec_auto_abschalten
 10170-10220  _rec_frueh_getrennt
 10035-10115  _rec_kategorie_melden
 10118-10167  _rec_totstreak_fortschreiben
  2859-2881   _record_check_outcome
   849-851    _redact_stream_urls
 11976-12046  _refresh_proxy_pool
  2636-2727   _resolve_via_html
  3079-3275   _resolve_via_webcast_api_v2
  3343-3431   _resolve_via_ytdlp
 24538-24667  _resolve_youtube_ingest
  2612-2633   _resolver_stumm
 13570-13581  _restream_active_sources
 14826-14981  _restream_avatar_feeder_start
 14984-14994  _restream_avatar_feeder_stop
 20712-20850  _restream_chat_guardian
 13738-13823  _restream_chat_push
 13900-13910  _restream_chat_push_async
 14508-14525  _restream_chatbild_start
 27832-27887  _restream_durchreicher
 15244-15259  _restream_fueller_cmd
 14360-14486  _restream_html_overlay_start
 14528-14548  _restream_html_overlay_stop
 21595-21608  _restream_liste_abgleichen
 13529-13552  _restream_overlay_files
 21346-21378  _restream_platform_state
 21554-21589  _restream_resume_after_restart
 13854-13871  _restream_soll_schreiben
 13874-13897  _restream_status_schreiben
 15120-15194  _restream_tts_enqueue_wav
 14151-14199  _restream_tts_feeder
 14148-14149  _restream_tts_fifo_path
 15071-15102  _restream_tts_start
 15104-15118  _restream_tts_stop
 21384-21551  _restream_verify_loop
 23348-23360  _retention_loop
 23342-23345  _retention_scan
  2980-2982   _room_is_abo
  6526-6681   _run_ai_call
 13078-13091  _run_async_from_flask
 28795-28803  _run_selfcheck_and_exit
 23363-23374  _s3_client
  8832-8902   _safe_send
  5382-5398   _sample_net_throughput
 28775-28792  _sc_bericht
 28716-28772  _sc_dienste
 28623-28713  _sc_ki_und_stimme
 28574-28620  _sc_umgebung
  2925-2955   _schedule_next_check
 23296-23339  _scheduler_loop
  4620-4622   _schema_pk
 13094-13099  _scraper_session
 25331-25370  _screen_full
 12476-12513  _sec_headers
  2596-2598   _select_stream_from_data_section
 28484-28571  _selfcheck
  9891-9925   _send_live_notice
  1488-1492   _should_defer_upload
 23888-23926  _shrink_for_discord
 11490-11523  _sicheres_ziel
 23176-23214  _sicherheits_erinnerung_loop
 27525-27542  _sign_health_check
 27545-27564  _sign_health_loop
  5158-5188   _sitzung_bestimmen
 21844-21857  _sparen_lage
  8445-8456   _spawn
 29228-29258  _spawn_from_flask
 26819-26825  _speicher_maps
 26828-26843  _speicher_pflegen
 19885-20183  _start_chat_listener
 26788-26802  _start_gesperrt
 13058-13075  _start_loop_watchdog
 12362-12411  _stats_loop
 12341-12344  _stats_output_path
 12347-12359  _stats_write
 22574-22584  _stimme_laenge
 22526-22540  _stimme_saubern
 22547-22571  _stimme_schon_gesagt
  9470-9486   _storage_cleanup_loop
 27584-27591  _story_for
  3874-3880   _stream_url_expiry
  3882-3887   _stream_url_ttl
 17732-17739  _streamer_persona_get
 23480-23638  _system_backup
 23647-23677  _system_backup_loop
 12896-12914  _task_auf_bot_schleife
 26329-26345  _telegram_befehlsmenue
  8513-8559   _telegram_polling_fehler
 26361-26396  _telegram_starten
  1546-1573   _telegram_ziele
 11850-11889  _test_proxy
 12272-12288  _testpush_resolve_live
 20606-20608  _text_schreiben
  8099-8107   _tg_botname
  8057-8096   _tg_ki_dialog
  9943-9953   _tg_migriert_laden
  9939-9940   _tg_migriert_pfad
  8808-8829   _tg_sprache_setzen
  9753-9763   _tg_topics_load_into_mem
  9750-9751   _tg_topics_path
  9765-9772   _tg_topics_save
 19341-19369  _titel_setzen
 19372-19393  _titel_verteilen
 11134-11144  _token_ok
  9850-9866   _topic_anlegen
  9775-9782   _topic_forget
 13305-13316  _tracking_max_duration
  4888-4902   _tracking_remove_cleanup
  4919-4931   _tracking_resume_cleanup
  1933-1956   _try_attach_file_handler
 22516-22524  _tts_cleanup
 27244-27264  _tunnel_lage
 27405-27457  _tunnel_wacht_loop
 22015-22068  _twitch_channel_status
 25373-25534  _twitch_chat_loop
 24324-24337  _twitch_clip_versuchen
 25184-25290  _twitch_eventsub_loop
  1677-1697   _upload_queue_abarbeiten
  1524-1544   _upload_queue_add
  1642-1650   _upload_queue_count
  1700-1744   _upload_queue_eintrag
  1494-1498   _upload_queue_load
  1747-1780   _upload_queue_nachher
  1484-1486   _upload_queue_path
  1627-1631   _upload_queue_remove
  1518-1522   _upload_queue_save
  1501-1516   _upload_queue_schreibbar
  1634-1640   _upload_queue_update
 10341-10365  _upload_rest_sichern
  1652-1674   _upload_window_loop
  8303-8310   _uptime_s
 13506-13515  _url_host
  3548-3646   _url_nachschlag
   929-933    _usage_record_claude
 27697-27719  _v37_pause_source
 27661-27671  _v37_restream_restart
 27674-27694  _v37_unpause_source
  8731-8775   _verbindung_verloren
  7242-7286   _viewer_sample_loop
 11273-11276  _wants_html
  8313-8327   _warn_empty_env
 27051-27176  _watchdog_loop
 24811-24819  _wchat_thank_ok
 27372-27402  _werkzeug_wacht_loop
 19613-19651  _whisper_get_model
  8404-8412   _whisper_native_section
 18654-18660  _whisper_pool
 19777-19809  _whisper_segments
 19653-19669  _whisper_stumm
 19690-19774  _whisper_transcribe
 13987-14011  _write_restream_overlay
 13949-13984  _write_restream_overlay_async
 25710-25755  _youtube_api_chat_loop
 22071-22174  _youtube_api_status
 22177-22244  _youtube_channel_status
 25758-25931  _youtube_chat_loop
 24340-24365  _youtube_clip_versuchen
 24673-24686  _youtube_restream_autoconfig
 24689-24713  _youtube_restream_autoconfig_inner
 24780-24808  _youtube_send
 22308-22349  _youtube_set_channel
 24716-24750  _yt_access_token
 25581-25640  _yt_api_nachricht
 25560-25578  _yt_bezahlt
 25646-25707  _yt_chat_lesen
 24753-24768  _yt_live_chat_id
 24776-24777  _yt_sendrate_cfg
 25537-25557  _yt_timeout
  3322-3323   _ytdlp_detect_available
  3338-3340   _ytdlp_einzeln
  3325-3336   _ytdlp_note_result
 12941-12943  _zombie_child_count
  7207-7239   _zuschauer_holen
 26878-26895  _zustand_kennzahlen
  8179-8203   about
  4801-4805   add_ai_log_entry
  5196-5290   add_recording
  4857-4880   add_tracking
  6684-6717   ai
  4368-4467   ai_chat
  4567-4577   ai_history_append
  4579-4584   ai_history_clear
  4556-4565   ai_history_load
  4541-4554   ai_rate_limit_check
  6746-6754   aireset
 19017-19036  azrael_chat
 25936-26039  brain_cmd
  3890-3895   build_recording_cmd
  4883-4886   bulk_add_trackings
  7525-7589   bulkadd
  9617-9733   check_all_trackings
  4934-4946   claim_live_transition
 17825-18586  class KickModerator
 15305-17575  class RestreamManager
  5106-5107   class _AufnahmeLockVerloren
  8667-8728   class _KickClusterSuche
 12160-12202  classify_proxy_anonymity
  6792-6989   cleanup
  5659-5665   cleanup_old_recordings
  5131-5138   clear_recording
 24368-24389  clip_moment
  7652-7728   cookies_cmd
  7731-7774   cookies_datei_cmd
  4848-4854   count_trackings_for_chat
  4788-4799   decide_preferred_recorder
  6184-6331   diag
 26210-26272  einnahmen_cmd
  4749-4765   finish_recording_attempt
  4907-4909   get_all_active_trackings
  5292-5295   get_all_recordings
  4727-4730   get_archive_entry
  2442-2447   get_cookie_health
  5362-5368   get_event_log
  4772-4786   get_last_recording_attempt
  3649-3691   get_live_status
  5373-5376   get_priority_poll_interval
  4767-4770   get_recent_recording_attempts
  5297-5300   get_recording_by_id
  4057-4086   get_redis
  5653-5657   get_storage_stats
  5412-5414   get_tiktok_status_distribution
  4948-4957   get_tracking_state
  4904-4905   get_trackings_for_group
 10429-10897  handle_recording_finished
 26321-26326  hilfe_cmd
  4635-4700   init_db
  5935-5973   live
  8905-8935   live_check_worker
  4141-4188   llm_chat
  4298-4339   llm_chat_sync
  4283-4295   llm_list_models
  5321-5354   log_event
  2059-2092   log_recording_failure
  7924-7973   logs_cmd
 28195-28474  main
  6720-6743   on_ai_media
  8050-8054   on_ai_reply
  8162-8176   on_azrael_mention
  8208-8238   on_callback
  9998-10016  on_chat_migration
  8116-8129   on_link_video
 19042-19147  oracle_handle
  7813-7816   pause_tracking
  5708-5713   profile_keyboard
  5888-5932   quelle
  7875-7921   quota
  9393-9467   reaper_loop
  5408-5410   record_tiktok_status
  6759-6789   recstatus
  4088-4096   redis_get_json
  4099-4105   redis_set_json
 26348-26358  report_cmd
 12205-12207  report_proxy_result
  2730-2772   resolve_tiktok_live_stream
  7819-7822   resume_tracking
 26399-26656  run_bot
 12793-12887  run_flask
  4808-4814   save_tiktok_check
  5110-5129   set_recording_file
  4912-4916   set_tracking_paused
 26306-26318  spenden_cmd
 10022-10033  split_and_send_video
  5798-5840   start
  4733-4747   start_recording_attempt
  6992-7030   stats
  5577-5630   stop_manual_recording
  7825-7872   stoprec
  7131-7139   summary_cmd
  7976-8047   sysres
  6333-6477   teststream
  5842-5883   tiktok
  7592-7649   topusers
  6021-6083   track
  5989-6018   track_exact
  6115-6182   tracklist
  5441-5575   trigger_manual_recording
  5036-5071   try_acquire_recording_lock
 26275-26303  unpause_cmd
  6085-6113   untrack
 26094-26207  update_cmd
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
discordeingabe.py      class Ungueltig, clip_gehoert, clip_stamm, event_text, event_zeit, farbe, grund, kuerzen, name, zeilen
discordlimits.py       aktuell_label, aktuell_mb, configure, describe, effective_upload_mb, gate_mb, guild_filesize_bytes, guild_limit_mb, track_grenze_je_mitglied
discordrang.py         admin_rolle, admin_rolle_traegt, ist_eigentuemer, kanal_einwand, macht_rechte, rang_einwand, rang_fuer_level, slug, vergabe_einwand, xp_fuer_level, xp_zu_level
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
