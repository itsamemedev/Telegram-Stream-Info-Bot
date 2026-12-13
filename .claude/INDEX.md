# NIGHTCRAWLER — Navigationskarte

Erzeugt von `python tools/ncpatch.py map`. Nach jeder Änderung an
Routen, Slash-Commands oder Top-Level-Funktionen neu erzeugen.
Zahlen sind Zeilennummern für `ncpatch show` / `ncpatch sym`.

## Flask-Routen in bot.py (34)

```
 11631  GET              /                                                dashboard
 13149  GET              /api/abo/status                                  api_abo_status
 13130  DELETE           /api/annotations/<int:aid>                       api_annotation_delete
 12248  GET              /api/automation/status                           api_automation_status
 12270  POST             /api/automation/toggle                           api_automation_toggle
 22424  GET              /api/channel/categories                          api_channel_categories
 22430  POST             /api/channel/set                                 api_channel_set
 22273  GET              /api/channels/status                             api_channels_status
 21975  GET/DELETE       /api/clip/<fn>                                   api_clip_file
 21958  GET              /api/clips                                       api_clips
 22004  POST/DELETE      /api/clips/clear                                 api_clips_clear
 21904  GET              /api/debug/threads                               api_debug_threads
 13135  GET              /api/events                                      api_events
 12626  GET              /api/events/stream                               api_events_stream
 12485  GET              /api/health                                      api_health
 21935  POST             /api/highlights/config                           api_highlights_config
 11561  POST             /api/login                                       dashboard_login_submit
 13367  GET/POST         /api/notifications/quiet-hours                   api_quiet_hours
 12555  GET              /api/notify/status                               api_notify_status
 12566  POST             /api/notify/test                                 api_notify_test
 13203  GET              /api/proxy/heatmap                               api_proxy_heatmap
 13180  GET              /api/proxy/trend                                 api_proxy_trend
 22022  GET              /api/tts/<fn>                                    api_tts_file
 22851  GET              /api/upload_window                               api_upload_window
 12728  GET              /archive/<int:eid>/download                      archive_download
 12754  GET              /download/<int:recording_id>                     download
 12687  GET              /health                                          health
 21773  GET              /healthz                                         healthz
 11552  GET              /login                                           dashboard_login_page
 11586  GET              /logout                                          dashboard_logout
 11593  GET              /manifest.webmanifest                            pwa_manifest
 22832  GET              /overlay                                         overlay_page
 11617  GET              /pwa-icon-<variant>.png                          pwa_icon
 11603  GET              /sw.js                                           pwa_service_worker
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
   345  GET              /api/backoff-watch                               api_backoff_watch   [nc/routes/beobachtung.py]
   290  POST             /api/backup/run                                  api_backup_run   [nc/routes/wartung.py]
   256  GET              /api/backup/status                               api_backup_status   [nc/routes/wartung.py]
   239  POST             /api/backup/system                               api_backup_system   [nc/routes/wartung.py]
   399  GET              /api/bandwidth/live                              api_bandwidth_live   [nc/routes/auskunft.py]
   534  GET              /api/beobachtung/dienste                         api_beobachtung_dienste   [nc/routes/beobachtung.py]
   527  GET              /api/beobachtung/lage                            api_beobachtung_lage   [nc/routes/beobachtung.py]
   549  POST             /api/beobachtung/steuern                         api_beobachtung_steuern   [nc/routes/beobachtung.py]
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
   248  POST             /api/kick/channel                                api_kick_channel_set   [nc/routes/kick.py]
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
   256  POST             /api/kickmod/say                                 api_kickmod_say   [nc/routes/kickmod.py]
   222  POST             /api/kickmod/start                               api_kickmod_start   [nc/routes/kickmod.py]
    83  GET              /api/kickmod/status                              api_kickmod_status   [nc/routes/kickmod.py]
   240  POST             /api/kickmod/stop                                api_kickmod_stop   [nc/routes/kickmod.py]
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
   270  GET              /api/profile/<username>                          api_profile   [nc/routes/beobachtung.py]
   609  POST             /api/profile/lookup-bulk                         api_profile_lookup_bulk   [nc/routes/beobachtung.py]
   567  GET              /api/profile/snapshots/<username>                api_profile_snapshots   [nc/routes/beobachtung.py]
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
   518  POST             /api/restream/<int:rid>/delete                   api_restream_delete   [nc/routes/restream.py]
   496  POST             /api/restream/<int:rid>/edit                     api_restream_edit   [nc/routes/restream.py]
   562  POST             /api/restream/<int:rid>/start                    api_restream_start   [nc/routes/restream.py]
   585  POST             /api/restream/<int:rid>/stop                     api_restream_stop   [nc/routes/restream.py]
   637  GET              /api/restream/chatfeed                           api_restream_chatfeed   [nc/routes/restream.py]
   465  POST             /api/restream/create                             api_restream_create   [nc/routes/restream.py]
   280  GET              /api/restream/deck                               api_restream_deck   [nc/routes/restream.py]
   775  GET              /api/restream/figur                              api_restream_figur   [nc/routes/restream.py]
   781  POST             /api/restream/figur                              api_restream_figur_setzen   [nc/routes/restream.py]
   172  GET              /api/restream/health                             api_restream_health   [nc/routes/restream.py]
   659  POST             /api/restream/layout                             api_restream_layout   [nc/routes/restream.py]
   428  GET              /api/restream/list                               api_restream_list   [nc/routes/restream.py]
   705  GET              /api/restream/pausenbild                         api_restream_pausenbild   [nc/routes/restream.py]
   725  POST             /api/restream/pausenbild                         api_restream_pausenbild_hochladen   [nc/routes/restream.py]
   751  DELETE           /api/restream/pausenbild                         api_restream_pausenbild_zuruecksetzen   [nc/routes/restream.py]
   712  GET              /api/restream/pausenbild/bild                    api_restream_pausenbild_bild   [nc/routes/restream.py]
   140  POST             /api/restream/report                             api_restream_report   [nc/routes/restream.py]
   598  POST             /api/restream/start_all                          api_restream_start_all   [nc/routes/restream.py]
   624  POST             /api/restream/stop_all                           api_restream_stop_all   [nc/routes/restream.py]
   205  GET              /api/restream/testpush                           api_testpush_status   [nc/routes/restream.py]
   230  POST             /api/restream/testpush                           api_testpush_run   [nc/routes/restream.py]
   403  GET              /api/restream/verify                             api_restream_verify   [nc/routes/restream.py]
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
    95  GET              /api/selftest                                    api_selftest   [nc/routes/selbsttest.py]
   456  GET              /api/shield/stats                                api_shield_stats   [nc/routes/auskunft.py]
   128  GET              /api/stats                                       api_stats   [nc/routes/stats.py]
   219  GET              /api/stats/failures-by-pattern                   api_failures_by_pattern   [nc/routes/stats.py]
   214  GET              /api/stats/tiktok-status                         api_tiktok_status   [nc/routes/stats.py]
   274  GET              /api/stats/timeline                              api_stats_timeline   [nc/routes/stats.py]
   114  GET              /api/storage                                     api_storage   [nc/routes/wartung.py]
   120  POST             /api/storage/cleanup                             api_storage_cleanup   [nc/routes/wartung.py]
   580  GET              /api/stream/inspect/<username>                   api_stream_inspect   [nc/routes/beobachtung.py]
   399  GET              /api/stream/timeline                             api_stream_timeline   [nc/routes/beobachtung.py]
   429  GET              /api/stream/transcript                           api_stream_transcript   [nc/routes/beobachtung.py]
   126  GET              /api/streamer/compare                            api_streamer_compare   [nc/routes/streamer.py]
   274  POST             /api/streamer/delete/<username>                  api_streamer_delete   [nc/routes/streamer.py]
    88  GET              /api/streamer/detail                             api_streamer_detail   [nc/routes/streamer.py]
   299  GET              /api/streamer/digest/<username>                  api_streamer_digest   [nc/routes/streamer.py]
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
   471  GET              /metrics                                         api_prometheus_metrics   [nc/routes/beobachtung.py]
   135  GET              /overlay/chat                                    overlay_chatbild   [nc/routes/overlay.py]
   150  GET              /overlay/chat.json                               overlay_chatbild_daten   [nc/routes/overlay.py]
```

## Discord-Slash-Commands in discordbot.py (67)

```
  2929  /about                  Ueber diesen Bot
  1322  /ai                     
  2929  /aireset                KI-Kontext zuruecksetzen
  1820  /ask                    
  1455  /assign_role            
  1522  /ban                    
  2885  /botstats               
  2929  /brain                  Brain-Lage: Regeln, Agenten, Empfehlungen
  2929  /bulkadd                Mehrere User auf einmal tracken · a b c
  2929  /cleanup                Alte Aufnahmen aufraeumen
  2181  /clearwarns             
  2843  /clip                   
  2828  /clipoftheweek          
  1968  /clips                  
  2929  /cookies                Cookie-Status — mit 'holen' selbst beziehen · [holen]
  1396  /create_category        
  1349  /create_channel         
  1440  /create_group           
  1411  /create_role            
  1373  /create_voice           
  1694  /daily                  
  2929  /diag                   Vollstaendige Diagnose
  2929  /einnahmen              Einnahmen und Spenden
  1858  /event                  
  1899  /events                 
  2037  /follow                 
  2017  /help                   
  1505  /kick                   
  1666  /leaderboard            
  2929  /live                   Live-Status sofort pruefen · @user
  1955  /livenow                
  2929  /logs                   Letzte Fehler aus dem Log
  2929  /pause                  Tracking pausieren · @user
  1991  /post_test              
  1778  /profile                
  1557  /purge                  
  2929  /quelle                 Stream-Quellen eines Live-Nutzers messen (alle Wege, ffprobe
  2929  /quota                  Speicher-Quota
  1653  /rank                   
  1943  /recstatus              
  1469  /remove_role            
  2929  /report                 Azrael-Sentinel-Wochenreport
  1335  /restream_status        
  2929  /resume                 Tracking fortsetzen · @user
  1483  /set_channel_perms      
  1617  /setup_community        
  1634  /setup_targets          
  1929  /spenden                
  2078  /stats                  
  1294  /status                 
  2929  /stoprec                Laufende Aufnahme sauber beenden · @user
  2212  /streaminfo             
  2929  /summary                Tageszusammenfassung
  2929  /sysres                 System-Ressourcen
  2929  /teststream             Recorder-Selbsttest · @user
  2929  /tiktok                 Profil-Analyse eines TikTok-Accounts · ‹name›
  1536  /timeout                
  2103  /topstreamers           
  2929  /topusers               Top-Streamer nach Aufnahmen
  1194  /track                  
  2929  /track_exact            Exakten Usernamen tracken (ohne Korrektur) · ‹name›
  1307  /tracklist              
  2053  /unfollow               
  2929  /unpause                Auto-pausierte Quelle wieder aktivieren · @user
  1247  /untrack                
  2126  /warn                   
  2161  /warnings               
```

## Discord-Events in discordbot.py (4)

```
  3033  on_member_join
  2990  on_message
  2950  on_raw_reaction_add
  3070  on_ready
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
  2324-2375   _award_xp
  1571-1587   _bereiche_bericht
   568-579    _clip_kopieren
  2540-2569   _clip_week_leader
  2593-2604   _clipoftheweek_loop
   679-732    _clips_einsortieren
  3189-3253   _community_events_loop
   370-379    _dc_abbruch_melden
  2294-2300   _dc_bereit
  2251-2273   _dc_client
   353-367    _dc_fehlerart
  2276-2285   _dc_offen
  2303-2315   _dc_warten
  3293-3328   _disc_automod_check
   486-491    _disc_sprache_setzen
  2378-2426   _discord_ai_automod
   904-946    _discord_automod
  2429-2449   _discord_azrael_reply
  2744-3146   _discord_run_once
   260-337    _discord_start
  1036-1048   _eingabe_satz
   382-436    _ensure_discord_invite
  3152-3186   _ensure_error_channel
   515-528    _ensure_rank_roles
  1157-1171   _ensure_team_roles
  3256-3286   _error_channel_loop
   963-977    _follow_erlaubt
   622-626    _getrackte_nutzer
   956-960    _guard
   837-901    _handle_voice_ai
   494-512    _is_admin
   594-619    _link_video
  2494-2502   _liveboard_loop
   980-982    _name_ungueltig
  1051-1085   _on_level_up
   760-761    _par_chat_id
  2572-2590   _post_clip_of_week
  2505-2523   _post_weekly_digest
   531-557    _provision_base_channels
  1001-1021   _rang_pruefen
   985-998    _rang_satz
  1935-2025   _reg_betrieb
  1590-1683   _reg_community_setup
  1686-1767   _reg_daily_profil
  1850-1922   _reg_events
  2028-2067   _reg_folgen
  1813-1847   _reg_frage
  1281-1337   _reg_info
  1497-1568   _reg_moderation
  1770-1810   _reg_profil
  1431-1494   _reg_rollen
  1340-1428   _reg_server
  1925-1932   _reg_spenden
  2070-2114   _reg_streamer
  2198-2248   _reg_system
  1185-1278   _reg_tracking
  2117-2195   _reg_verwarnungen
  1120-1154   _run_tg_handler
   823-834    _shim_chat_id
  2702-2731   _stern_an_telegram
  2734-2741   _stern_anspruch_zurueck
  2607-2699   _stern_highlight
   177-239    _uebernehmen
   582-591    _umzugsmarken
  2458-2491   _update_liveboard
  1024-1033   _vergabe_pruefen
   809-820    _voice_dauer
   780-787    _voice_max_s
   790-806    _voice_zulassen
  2526-2537   _weekly_digest_loop
   560-565    _ziel_guild
   629-676    _ziele_abgleichen
   741-757    _ziele_sync_loop
   735-738    _ziele_takt_min
   242-245    starte
```

## Top-Level-Symbole in bot.py (628 Funktionen, 4 Klassen)

```
 27998-28020  _abbruch_datenbank_unlesbar
  2979-2980   _abo_key
  3000-3018   _abo_probe_dump
 28122-28138  _abschied_wachen
 28141-28159  _abschluss
 17784-17791  _ad_allowlist
 18947-18953  _agent_for
 18956-18972  _ai_telemetry
 19615-19633  _alert
 23277-23327  _alert_monitor_loop
 20352-20409  _alte_beilagen_einsammeln
 23714-23776  _announce_loop
  3931-3941   _anthropic_key
  3944-3946   _anthropic_model
 11059-11062  _arg_int
  2971-2976   _as_dict
 27684-27693  _async_exc_handler
 19836-19858  _audio_tap_cmd
 20921-20980  _audio_tap_melden
 19872-19896  _audio_tap_sammler
 24049-24098  _aufnahme_an_server
 10443-10480  _aufnahme_beim_stopp_sichern
 20294-20315  _aufnahme_chat_ausklang
 20278-20291  _aufnahme_chat_beginnen
 20437-20458  _aufnahme_chat_dienst
 20662-20734  _aufnahme_chat_einarbeiten
 20273-20275  _aufnahme_chat_modus
 20461-20510  _aufnahme_chat_nachtrag
 20318-20349  _aufnahme_chat_vormerken
 20428-20434  _aufnahme_chat_wecken
 26800-26802  _aufnahme_deckel
 20513-20539  _aufnahme_fertigmachen
 23963-24032  _aufnahme_nach_discord
 10483-10501  _aufnahme_platz_frei
 10368-10413  _aufnahme_verteilen
 28086-28106  _aufnahmen_abschliessen
 28023-28083  _aufraeumen
 24980-24989  _auszeit_gescheitert
 11351-11420  _auth_cookie
 11305-11347  _auth_guard
  2199-2204   _auto_on
 21636-21662  _auto_restream_loop
 15060-15093  _avatar_figur_anwenden
 14695-14708  _avatar_figur_melden
 15022-15057  _avatar_figur_tauschen
 14650-14692  _avatar_frames_laden
 14711-14749  _avatar_mund_laden
 14752-14768  _avatar_mundlage
  1314-1331   _avatar_pfade
 14771-14785  _avatar_satz_fehlt
 14788-14848  _avatar_satz_laden
 24963-24966  _azrael_angesprochen
 17834-17847  _azrael_brain_kontext
 25102-25122  _azrael_broadcast_reply
 24914-24945  _azrael_chat_reply
 24886-24911  _azrael_chat_should_reply
 25030-25032  _azrael_gate_cfg
  4477-4493   _azrael_ki
 18975-18989  _azrael_live_state
  4496-4519   _azrael_lokal
 24969-24974  _azrael_nur_lesend
 22718-22732  _azrael_overlay_state
 19031-19039  _azrael_persona_kern
 19494-19551  _azrael_proactive_loop
 24948-24960  _azrael_quote
 18795-18851  _azrael_reaction_to_chats
 25035-25042  _azrael_reply_all_chats
  4522-4537   _azrael_schweigt_melden
 24873-24883  _azrael_self_names
 25070-25099  _azrael_send_to
 14611-14647  _azrael_spricht
 15222-15235  _azrael_stimme_stumm
 18995-19028  _azrael_system
 23411-23414  _backup_active
 23492-23505  _backup_loop
  5742-5765   _betreiber_pruefen
 26889-26893  _betrieb
 27757-27766  _brain_crowdsec_snap
 27925-27928  _brain_db_health
 26085-26125  _brain_fragen
 23198-23207  _brain_growth_loop
 11760-11787  _brain_growth_snapshot
  2890-2924   _brain_hint_delay
 27829-27864  _brain_moderation_snap
  7085-7113   _brain_notify
 27931-27953  _brain_recording_snap
 27769-27826  _brain_restream_health
 27956-27969  _brain_tiktok_status_snap
 12601-12622  _browser_push
 15303-15307  _build_restream_cmd
  5768-5795   _can_stop_tracking
  2310-2332   _capture_set_cookies
 13233-13236  _cfg_get
 13239-13241  _cfg_set
 22381-22420  _channel_set_all
 13676-13679  _chat_connected
 13682-13698  _chat_disconnected
 20422-20425  _chat_einarbeiten_async
 19225-19245  _chat_hype
  9859-9889   _chat_is_forum
 24992-25024  _chat_ki_einstufen
 20242-20267  _chat_listener_abbauen
 19248-19260  _chat_meme_pruefen
 10031-10066  _chat_migriert
 10069-10070  _chat_migriert_async
 13712-13714  _chat_sanitize
 13661-13673  _chat_stat
  4349-4361   _check_ai_models_sync
 11955-11998  _classify_pool_anonymity
   938-960    _claude_chat_sync_metered
 11104-11110  _client_ip
 24515-24529  _clip_chat_ass
 23860-23906  _clip_prune
 23909-23919  _clip_recfile_for
 24426-24503  _clip_schneiden
 24532-24538  _clip_should_velocity
 24101-24187  _clip_to_discord
 20623-20628  _clips_abwarten
  4131-4140   _close_ai_session
 25153-25168  _cohost_broadcast
 25138-25139  _cohost_cfg
 25195-25207  _cohost_fire_highlight
 25142-25150  _cohost_gate
 25171-25192  _cohost_highlight
  7463-7524   _cookie_alarm_loop
  2400-2401   _cookie_autofetch_info
  2384-2388   _cookie_autorefresh_info
 27354-27376  _cookie_bezug_loop
 27379-27404  _cookie_bezug_runde
  2287-2291   _cookie_header
 11113-11118  _cookie_sicher
  2413-2427   _cookies_selbst_holen
  4627-4629   _create_index_safe
  7349-7376   _daily_summary_loop
  3457-3482   _darf_ytdlp_nachschlagen
 12769-12790  _dashboard_adresse
 11133-11137  _dashboard_hostnamen
  1596-1626   _dashboard_trackings_umziehen
 24506-24512  _datei_weg
 23251-23274  _db_maintenance_loop
  7299-7346   _db_vacuum_loop
 12793-12802  _deck_intern_url
 17807-17831  _detect_foreign_ad
  1877-1888   _diag_path_owner
 19315-19360  _director_finalize
 20911-20918  _director_for
 19264-19312  _director_mark
 24339-24342  _disc_state_get
 24345-24352  _disc_state_set
 24035-24046  _discord_aufnahme_gilden
 23179-23188  _discord_bot_starten
 23142-23153  _discord_einladung_merken
 23191-23195  _discord_invite
 23156-23176  _discord_kontext
 24300-24336  _discord_live_thread
 19554-19566  _discord_notify
 23114-23139  _discord_ops_alert
 24198-24296  _discord_post_user
 23779-23785  _discord_stop
  7379-7460   _disk_alarm_loop
 27225-27276  _disk_autoclean
 27540-27553  _disk_guard_loop
 14590-14597  _drossel_hoeher
 14586-14587  _drossel_stufe
 14600-14608  _drossel_zuruecksetzen
 12971-12973  _dump_all_threads
 26896-26910  _einstellungen_startzeile
  2459-2540   _ensure_cookie_file_netscape
  9960-9963   _ensure_notify_topic
 12105-12142  _ensure_proxy_ready
  9899-9922   _ensure_topic
   781-783    _env_int
   786-788    _env_int_range
 19599-19612  _event_webhook
 13459-13472  _evolution_loop
  6491-6525   _extract_file_payload
  1578-1593   _fanout_ziele
 28162-28227  _fatal_vom_botteil
 26805-26820  _fd_grenze_anheben
  5310-5320   _fehler_text
 11050-11056  _feld_falsch_handler
 11854-11872  _fetch_proxy_list
 20211-20239  _fetch_tiktok_room_id
   866-869    _ff_cmd
 20636-20659  _ffprobe_masse
 14514-14530  _fifo_schreiber_wecken
 14302-14307  _find_chromium
  3852-3854   _find_external_recorder
  2603-2605   _find_stream_urls
 13282-13307  _fire_webhooks
  8425-8435   _fork_safe
   971-984    _freeai_chat_sync_metered
  4119-4128   _get_ai_session
  8253-8293   _get_live_info
  3300-3307   _get_resolve_semaphore
  9031-9466   _handle_single_tracking
 27009-27011  _hb
 27014-27031  _hb_while
 21889-21900  _healthz_fuer_aufrufer
 27055-27083  _heap_zurueckgeben
 11424-11441  _herkunft_guard
 13726-13728  _highlight_cfg
 13731-13760  _highlight_observe
 12805-12815  _htmlov_basis_url
 14374-14382  _htmlov_bild_schreiben
 14343-14371  _htmlov_dauerbrowser
 14322-14340  _htmlov_screenshot_cmd
 14310-14319  _htmlov_url
 19898-19908  _httpx_proxy
 13315-13327  _in_quiet_hours
 27984-27995  _init_db_oder_abbruch
 28841-28872  _install_fast_eventloop
 12976-12992  _install_faulthandler
 21682-21691  _intel_ensure_schema
 21734-21769  _intel_index_loop
 21703-21718  _intel_index_one
 21694-21700  _intel_semantic
  5720-5740   _is_authorized
  8792-8813   _is_dead
  2099-2106   _is_process_running
  7115-7122   _is_quiet_hours
  1467-1476   _is_upload_window
  5142-5157   _iso
 11121-11130  _ist_lokal
 11033-11046  _json_error_handler
  5977-5988   _kein_handle_text
  4193-4212   _ki_nach_deckwahl
  4270-4279   _ki_rueckfall_melden
  8667-8674   _kick_cluster_gefunden
  8602-8664   _kick_cluster_weiter
  7164-7206   _kick_follower_count
  7148-7151   _kick_slug
  8572-8599   _kick_ws_pause
 27972-27981  _kickmod_boot
 11490-11507  _koerper_guard
 22616-22627  _kokoro_melden
 22630-22644  _kokoro_sagen
 27320-27323  _lagebild_discord_aufnahme
 27333-27337  _lagebild_kick_chat
 27326-27330  _lagebild_overlay
 27340-27342  _lagebild_spendenziel
 27307-27317  _lagebild_upload
 13344-13346  _latest_popularity
  2033-2042   _laufstand
 27495-27537  _laufstand_loop
 26933-26971  _leistung_erheben
  8142-8169   _link_video_senden
  9018-9029   _live_check_frist_melden
  3034-3047   _live_ohne_stream
 21319-21368  _live_react_loop
 20983-21305  _live_react_worker
  3700-3814   _live_status_aufloesen
 18854-18865  _live_transcript_push
 21307-21317  _live_users
 19421-19491  _living_title_loop
 23417-23489  _local_backup_scan
  5076-5105   _lock_update
 11006-11029  _log_5xx
 26974-27006  _log_schleuse_pruefen
   856-863    _log_sicher
 15315-15327  _looks_like_codec_err
 15310-15312  _looks_like_source_expired
  8511-8520   _loop_erholt
  8477-8508   _loop_fehler
 12995-13004  _loop_heartbeat
 26711-26744  _loop_lag_monitor
 26758-26778  _loop_stockung_melden
 26781-26791  _loop_takt_starten
 13007-13080  _loop_watchdog_thread
 18731-18748  _loyalty_add
 18722-18728  _loyalty_get
 18751-18759  _loyalty_top
  5421-5440   _manual_status
  8815-8816   _mark_dead
 12325-12341  _marketing_loop
 25049-25067  _maybe_handle_command
 27639-27663  _maybe_hype_clip
 23829-23857  _meme_klassifizieren
 20542-20544  _meme_reel_an
 20547-20620  _meme_zusammenschnitt
  4614-4619   _migrate_columns
 25337-25348  _mod_is_exempt
 25351-25356  _mod_warn_first
 25359-25362  _mod_warn_text
 13501-13520  _modlog
 13484-13498  _modlog_schreiben
  1122-1124   _multistream_targets
  3485-3521   _nachschlag_ytdlp
  8438-8439   _nc_create_subprocess_exec
  8442-8443   _nc_create_subprocess_shell
 12439-12456  _news_loop
 13543-13545  _normalize_ingest
  2821-2838   _note_check_duration
  9954-9957   _notify_topic_name
  4215-4220   _nur_free
  4223-4227   _nur_free_sync
  4230-4267   _nur_lokal_sync
  3025-3031   _offline_ergebnis
  3524-3547   _ohne_url_melden
 18880-18888  _oracle_memories
 19175-19209  _oracle_memorize
 18891-18904  _oracle_persona
 18873-18877  _oracle_recent_text
 13949-13950  _ov_atomic_write
 13940-13942  _ov_bar
 17712-17724  _ov_clip_text
 13945-13946  _ov_oneline
 14039-14100  _overlay_kanalweit
 22767-22825  _overlay_push
 14256-14299  _overlay_render_size
 14103-14130  _overlay_sendebild_schreiben
 13612-13616  _overlay_session_reset
 22734-22736  _overlay_src_ok
 13959-13971  _overlay_takt
 17794-17804  _own_invites
 19697-19712  _parakeet_melden
 14251-14253  _parse_size
 15287-15296  _pause_avatar_feeder
  7779-7812   _pause_resume_cmd
  2338-2382   _persist_refreshed_cookies
  2241-2273   _pick_checked_pull_proxy
 11187-11202  _pin_auth_value
 11294-11295  _pin_clear_fail
 11258-11261  _pin_global_gesperrt
 11208-11219  _pin_hmac_schluessel
 11264-11271  _pin_locked
 11274-11291  _pin_note_fail
 11222-11246  _pin_ok
 22518-22543  _piper_pick_model
 22647-22712  _piper_say
 13244-13279  _post_json_threaded
 14230-14248  _probe_video_size
  2127-2144   _proc_is_recorder
 12074-12102  _proxy_pool_refresh_loop
  2207-2238   _proxy_report_recording
  9605-9689   _pruef_runde
  9564-9602   _pruefstand_melden
 26840-26851  _pruefung_verworfen
 12961-12963  _prune_stall_dumps
  2404-2410   _pull_proxy_still
 19570-19596  _push_notify
 11510-11512  _pwa_dir
 11923-11940  _quick_validate_proxy
 13310-13312  _quiet_hours_config
 11453-11486  _rate_guard
  3050-3078   _raumsperre_fragen
 18692-18698  _react_warn
  8340-8379   _reap_proc
 11140-11156  _rebinding_melden
 10298-10365  _rec_auto_abschalten
 10245-10295  _rec_frueh_getrennt
 10110-10190  _rec_kategorie_melden
 10193-10242  _rec_totstreak_fortschreiben
  2861-2883   _record_check_outcome
   851-853    _redact_stream_urls
 12001-12071  _refresh_proxy_pool
  2638-2729   _resolve_via_html
  3081-3277   _resolve_via_webcast_api_v2
  3345-3433   _resolve_via_ytdlp
 24572-24701  _resolve_youtube_ingest
  2614-2635   _resolver_stumm
 13595-13606  _restream_active_sources
 14851-15006  _restream_avatar_feeder_start
 15009-15019  _restream_avatar_feeder_stop
 20737-20875  _restream_chat_guardian
 13763-13848  _restream_chat_push
 13925-13935  _restream_chat_push_async
 14533-14550  _restream_chatbild_start
 27867-27922  _restream_durchreicher
 15269-15284  _restream_fueller_cmd
 14385-14511  _restream_html_overlay_start
 14553-14573  _restream_html_overlay_stop
 21620-21633  _restream_liste_abgleichen
 13554-13577  _restream_overlay_files
 21371-21403  _restream_platform_state
 21579-21614  _restream_resume_after_restart
 13879-13896  _restream_soll_schreiben
 13899-13922  _restream_status_schreiben
 15145-15219  _restream_tts_enqueue_wav
 14176-14224  _restream_tts_feeder
 14173-14174  _restream_tts_fifo_path
 15096-15127  _restream_tts_start
 15129-15143  _restream_tts_stop
 21409-21576  _restream_verify_loop
 23382-23394  _retention_loop
 23376-23379  _retention_scan
  2982-2984   _room_is_abo
  6528-6683   _run_ai_call
 13103-13116  _run_async_from_flask
 28830-28838  _run_selfcheck_and_exit
 23397-23408  _s3_client
  8847-8894   _safe_send
  8918-8977   _safe_send_eins
  5384-5400   _sample_net_throughput
 28810-28827  _sc_bericht
 28751-28807  _sc_dienste
 28658-28748  _sc_ki_und_stimme
 28609-28655  _sc_umgebung
  2927-2957   _schedule_next_check
 23330-23373  _scheduler_loop
  4622-4624   _schema_pk
 13119-13124  _scraper_session
 25365-25404  _screen_full
 12501-12538  _sec_headers
  2598-2600   _select_stream_from_data_section
 28519-28606  _selfcheck
  9966-10000  _send_live_notice
  1490-1494   _should_defer_upload
 23922-23960  _shrink_for_discord
 11515-11548  _sicheres_ziel
 23210-23248  _sicherheits_erinnerung_loop
 27560-27577  _sign_health_check
 27580-27599  _sign_health_loop
  5160-5190   _sitzung_bestimmen
 21869-21882  _sparen_lage
  8455-8466   _spawn
 29263-29293  _spawn_from_flask
 26854-26860  _speicher_maps
 26863-26878  _speicher_pflegen
 19910-20208  _start_chat_listener
 26823-26837  _start_gesperrt
 13083-13100  _start_loop_watchdog
 12387-12436  _stats_loop
 12366-12369  _stats_output_path
 12372-12384  _stats_write
 22603-22613  _stimme_laenge
 22555-22569  _stimme_saubern
 22576-22600  _stimme_schon_gesagt
  9545-9561   _storage_cleanup_loop
 27619-27626  _story_for
  3876-3882   _stream_url_expiry
  3884-3889   _stream_url_ttl
 17757-17764  _streamer_persona_get
 23514-23672  _system_backup
 23681-23711  _system_backup_loop
 12921-12939  _task_auf_bot_schleife
 26363-26379  _telegram_befehlsmenue
  8523-8569   _telegram_polling_fehler
 26395-26430  _telegram_starten
  1548-1575   _telegram_ziele
 11875-11914  _test_proxy
 12297-12313  _testpush_resolve_live
 20631-20633  _text_schreiben
  8904-8915   _tg_abgelehnt_melden
  8109-8117   _tg_botname
  8897-8901   _tg_html_modus
  8067-8106   _tg_ki_dialog
 10018-10028  _tg_migriert_laden
 10014-10015  _tg_migriert_pfad
  8818-8839   _tg_sprache_setzen
  9828-9838   _tg_topics_load_into_mem
  9825-9826   _tg_topics_path
  9840-9847   _tg_topics_save
 19366-19394  _titel_setzen
 19397-19418  _titel_verteilen
 11159-11169  _token_ok
  9925-9941   _topic_anlegen
  9850-9857   _topic_forget
 13330-13341  _tracking_max_duration
  4890-4904   _tracking_remove_cleanup
  4921-4933   _tracking_resume_cleanup
  1935-1958   _try_attach_file_handler
 22545-22553  _tts_cleanup
 27279-27299  _tunnel_lage
 27440-27492  _tunnel_wacht_loop
 22040-22093  _twitch_channel_status
 25407-25568  _twitch_chat_loop
 24358-24371  _twitch_clip_versuchen
 25218-25324  _twitch_eventsub_loop
  1679-1699   _upload_queue_abarbeiten
  1526-1546   _upload_queue_add
  1644-1652   _upload_queue_count
  1702-1746   _upload_queue_eintrag
  1496-1500   _upload_queue_load
  1749-1782   _upload_queue_nachher
  1486-1488   _upload_queue_path
  1629-1633   _upload_queue_remove
  1520-1524   _upload_queue_save
  1503-1518   _upload_queue_schreibbar
  1636-1642   _upload_queue_update
 10416-10440  _upload_rest_sichern
  1654-1676   _upload_window_loop
  8313-8320   _uptime_s
 13531-13540  _url_host
  3550-3648   _url_nachschlag
   931-935    _usage_record_claude
 27732-27754  _v37_pause_source
 27696-27706  _v37_restream_restart
 27709-27729  _v37_unpause_source
  8741-8785   _verbindung_verloren
  7244-7288   _viewer_sample_loop
 11298-11301  _wants_html
  8323-8337   _warn_empty_env
 27086-27211  _watchdog_loop
 24845-24853  _wchat_thank_ok
 27407-27437  _werkzeug_wacht_loop
 19638-19676  _whisper_get_model
  8414-8422   _whisper_native_section
 18679-18685  _whisper_pool
 19802-19834  _whisper_segments
 19678-19694  _whisper_stumm
 19715-19799  _whisper_transcribe
 14012-14036  _write_restream_overlay
 13974-14009  _write_restream_overlay_async
 25744-25789  _youtube_api_chat_loop
 22096-22199  _youtube_api_status
 22202-22269  _youtube_channel_status
 25792-25965  _youtube_chat_loop
 24374-24399  _youtube_clip_versuchen
 24707-24720  _youtube_restream_autoconfig
 24723-24747  _youtube_restream_autoconfig_inner
 24814-24842  _youtube_send
 22337-22378  _youtube_set_channel
 24750-24784  _yt_access_token
 25615-25674  _yt_api_nachricht
 25594-25612  _yt_bezahlt
 25680-25741  _yt_chat_lesen
 24787-24802  _yt_live_chat_id
 24810-24811  _yt_sendrate_cfg
 25571-25591  _yt_timeout
  3324-3325   _ytdlp_detect_available
  3340-3342   _ytdlp_einzeln
  3327-3338   _ytdlp_note_result
 12966-12968  _zombie_child_count
  7209-7241   _zuschauer_holen
 26913-26930  _zustand_kennzahlen
  8189-8213   about
  4803-4807   add_ai_log_entry
  5198-5292   add_recording
  4859-4882   add_tracking
  6686-6719   ai
  4370-4469   ai_chat
  4569-4579   ai_history_append
  4581-4586   ai_history_clear
  4558-4567   ai_history_load
  4543-4556   ai_rate_limit_check
  6748-6756   aireset
 19042-19061  azrael_chat
 25970-26073  brain_cmd
  3892-3897   build_recording_cmd
  4885-4888   bulk_add_trackings
  7527-7591   bulkadd
  9692-9808   check_all_trackings
  4936-4948   claim_live_transition
 17850-18611  class KickModerator
 15330-17600  class RestreamManager
  5108-5109   class _AufnahmeLockVerloren
  8677-8738   class _KickClusterSuche
 12185-12227  classify_proxy_anonymity
  6794-6991   cleanup
  5661-5667   cleanup_old_recordings
  5133-5140   clear_recording
 24402-24423  clip_moment
  7654-7730   cookies_cmd
  7733-7776   cookies_datei_cmd
  4850-4856   count_trackings_for_chat
  4790-4801   decide_preferred_recorder
  6186-6333   diag
 26244-26306  einnahmen_cmd
  4751-4767   finish_recording_attempt
  4909-4911   get_all_active_trackings
  5294-5297   get_all_recordings
  4729-4732   get_archive_entry
  2444-2449   get_cookie_health
  5364-5370   get_event_log
  4774-4788   get_last_recording_attempt
  3651-3693   get_live_status
  5375-5378   get_priority_poll_interval
  4769-4772   get_recent_recording_attempts
  5299-5302   get_recording_by_id
  4059-4088   get_redis
  5655-5659   get_storage_stats
  5414-5416   get_tiktok_status_distribution
  4950-4959   get_tracking_state
  4906-4907   get_trackings_for_group
 10504-10972  handle_recording_finished
 26355-26360  hilfe_cmd
  4637-4702   init_db
  5937-5975   live
  8980-9010   live_check_worker
  4143-4190   llm_chat
  4300-4341   llm_chat_sync
  4285-4297   llm_list_models
  5323-5356   log_event
  2061-2094   log_recording_failure
  7926-7983   logs_cmd
 28230-28509  main
  6722-6745   on_ai_media
  8060-8064   on_ai_reply
  8172-8186   on_azrael_mention
  8218-8248   on_callback
 10073-10091  on_chat_migration
  8126-8139   on_link_video
 19067-19172  oracle_handle
  7815-7818   pause_tracking
  5710-5715   profile_keyboard
  5890-5934   quelle
  7877-7923   quota
  9468-9542   reaper_loop
  5410-5412   record_tiktok_status
  6761-6791   recstatus
  4090-4098   redis_get_json
  4101-4107   redis_set_json
 26382-26392  report_cmd
 12230-12232  report_proxy_result
  2732-2774   resolve_tiktok_live_stream
  7821-7824   resume_tracking
 26433-26691  run_bot
 12818-12912  run_flask
  4810-4816   save_tiktok_check
  5112-5131   set_recording_file
  4914-4918   set_tracking_paused
 26340-26352  spenden_cmd
 10097-10108  split_and_send_video
  5800-5842   start
  4735-4749   start_recording_attempt
  6994-7032   stats
  5579-5632   stop_manual_recording
  7827-7874   stoprec
  7133-7141   summary_cmd
  7986-8057   sysres
  6335-6479   teststream
  5844-5885   tiktok
  7594-7651   topusers
  6023-6085   track
  5991-6020   track_exact
  6117-6184   tracklist
  5443-5577   trigger_manual_recording
  5038-5073   try_acquire_recording_lock
 26309-26337  unpause_cmd
  6087-6115   untrack
 26128-26241  update_cmd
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
jsonsicher.py          discord_absichern, dumps, flask_provider, loads, standard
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
paketlage.py           abgeloest, befunde, entfernbar, fassung, grenzen, installiert, melden, verlangt_von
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
tghtml.py              class Abgelehnt, klartext, parsen, pruefen, teilen, vorbereiten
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
test_m6.py             class FreeaiMock, class LlamaCppMock, main
test_m7.py             db_conn, main
```
