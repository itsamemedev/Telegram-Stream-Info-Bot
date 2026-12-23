# NIGHTCRAWLER — Navigationskarte

Erzeugt von `python tools/ncpatch.py map`. Nach jeder Änderung an
Routen, Slash-Commands oder Top-Level-Funktionen neu erzeugen.
Zahlen sind Zeilennummern für `ncpatch show` / `ncpatch sym`.

## Flask-Routen in bot.py (34)

```
 11641  GET              /                                                dashboard
 13159  GET              /api/abo/status                                  api_abo_status
 13140  DELETE           /api/annotations/<int:aid>                       api_annotation_delete
 12258  GET              /api/automation/status                           api_automation_status
 12280  POST             /api/automation/toggle                           api_automation_toggle
 22479  GET              /api/channel/categories                          api_channel_categories
 22485  POST             /api/channel/set                                 api_channel_set
 22328  GET              /api/channels/status                             api_channels_status
 22036  GET/DELETE       /api/clip/<fn>                                   api_clip_file
 22019  GET              /api/clips                                       api_clips
 22065  POST/DELETE      /api/clips/clear                                 api_clips_clear
 21965  GET              /api/debug/threads                               api_debug_threads
 13145  GET              /api/events                                      api_events
 12636  GET              /api/events/stream                               api_events_stream
 12495  GET              /api/health                                      api_health
 21996  POST             /api/highlights/config                           api_highlights_config
 11571  POST             /api/login                                       dashboard_login_submit
 13377  GET/POST         /api/notifications/quiet-hours                   api_quiet_hours
 12565  GET              /api/notify/status                               api_notify_status
 12576  POST             /api/notify/test                                 api_notify_test
 13213  GET              /api/proxy/heatmap                               api_proxy_heatmap
 13190  GET              /api/proxy/trend                                 api_proxy_trend
 22083  GET              /api/tts/<fn>                                    api_tts_file
 22909  GET              /api/upload_window                               api_upload_window
 12738  GET              /archive/<int:eid>/download                      archive_download
 12764  GET              /download/<int:recording_id>                     download
 12697  GET              /health                                          health
 21834  GET              /healthz                                         healthz
 11562  GET              /login                                           dashboard_login_page
 11596  GET              /logout                                          dashboard_logout
 11603  GET              /manifest.webmanifest                            pwa_manifest
 22890  GET              /overlay                                         overlay_page
 11627  GET              /pwa-icon-<variant>.png                          pwa_icon
 11613  GET              /sw.js                                           pwa_service_worker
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
   310  GET/POST         /api/auto-archive-rules                          api_archive_rules   [nc/routes/wartung.py]
   335  DELETE           /api/auto-archive-rules/<int:rule_id>            api_archive_rule_delete   [nc/routes/wartung.py]
   340  POST             /api/auto-archive-rules/run                      api_archive_rules_run   [nc/routes/wartung.py]
   164  GET              /api/azrael/agents                               api_azrael_agents   [nc/routes/azrael.py]
   100  POST             /api/azrael/ask                                  api_azrael_ask   [nc/routes/azrael.py]
   224  GET/POST         /api/azrael/context                              api_azrael_context   [nc/routes/azrael.py]
   121  GET              /api/azrael/core                                 api_azrael_core   [nc/routes/azrael.py]
   345  POST             /api/azrael/live_pause                           api_azrael_live_pause   [nc/routes/azrael.py]
   331  GET              /api/azrael/live_status                          api_azrael_live_status   [nc/routes/azrael.py]
   353  POST             /api/azrael/live_test                            api_azrael_live_test   [nc/routes/azrael.py]
   175  GET              /api/azrael/memories                             api_azrael_memories   [nc/routes/azrael.py]
   421  POST             /api/azrael/persona                              api_azrael_persona_set   [nc/routes/azrael.py]
   412  GET              /api/azrael/personas                             api_azrael_personas   [nc/routes/azrael.py]
   317  GET              /api/azrael/piper_status                         api_azrael_piper_status   [nc/routes/azrael.py]
   191  POST             /api/azrael/react                                api_azrael_react   [nc/routes/azrael.py]
   233  GET              /api/azrael/reaction                             api_azrael_reaction   [nc/routes/azrael.py]
   245  GET              /api/azrael/reactions                            api_azrael_reactions   [nc/routes/azrael.py]
   376  GET              /api/azrael/transcript                           api_azrael_transcript   [nc/routes/azrael.py]
   283  POST             /api/azrael/tts_test                             api_azrael_tts_test   [nc/routes/azrael.py]
   269  GET              /api/azrael/voices                               api_azrael_voices   [nc/routes/azrael.py]
   383  GET/POST         /api/azrael/whisper_model                        api_azrael_whisper_model   [nc/routes/azrael.py]
   345  GET              /api/backoff-watch                               api_backoff_watch   [nc/routes/beobachtung.py]
   290  POST             /api/backup/run                                  api_backup_run   [nc/routes/wartung.py]
   256  GET              /api/backup/status                               api_backup_status   [nc/routes/wartung.py]
   239  POST             /api/backup/system                               api_backup_system   [nc/routes/wartung.py]
   399  GET              /api/bandwidth/live                              api_bandwidth_live   [nc/routes/auskunft.py]
   534  GET              /api/beobachtung/dienste                         api_beobachtung_dienste   [nc/routes/beobachtung.py]
   527  GET              /api/beobachtung/lage                            api_beobachtung_lage   [nc/routes/beobachtung.py]
   549  POST             /api/beobachtung/steuern                         api_beobachtung_steuern   [nc/routes/beobachtung.py]
   376  GET              /api/bookmarks                                   api_bookmarks_list   [nc/routes/auskunft.py]
   194  GET              /api/brain                                       api_brain   [nc/routes/brain.py]
   132  GET              /api/brain/alarms                                api_brain_alarms   [nc/routes/brain.py]
   117  GET              /api/brain/creator                               api_brain_creator   [nc/routes/brain.py]
    94  GET              /api/brain/graph                                 api_brain_graph   [nc/routes/brain.py]
   159  GET              /api/brain/growth                                api_brain_growth   [nc/routes/brain.py]
    81  GET              /api/brain/health                                api_brain_health   [nc/routes/brain.py]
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
    87  POST             /api/donations/add                               api_donations_add   [nc/routes/money.py]
   133  GET              /api/donations/manual                            api_donations_manual   [nc/routes/money.py]
   147  POST             /api/donations/manual/<int:rid>/delete           api_donations_manual_delete   [nc/routes/money.py]
    61  POST             /api/donations/reset                             api_donations_reset   [nc/routes/money.py]
   162  GET              /api/donations/summary                           api_donations_summary   [nc/routes/money.py]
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
   221  GET              /api/finanzamt/entries                           api_finanzamt_entries   [nc/routes/money.py]
   241  POST             /api/finanzamt/entry                             api_finanzamt_add   [nc/routes/money.py]
   268  GET              /api/finanzamt/export.csv                        api_finanzamt_csv   [nc/routes/money.py]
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
   162  GET              /api/insights/activity-clock                     api_insights_activity_clock   [nc/routes/insights.py]
    45  GET              /api/insights/best-times/<username>              api_insights_best_times   [nc/routes/insights.py]
   152  GET              /api/insights/catch-rate                         api_insights_catch_rate   [nc/routes/insights.py]
   127  GET              /api/insights/growth/<username>                  api_insights_growth   [nc/routes/insights.py]
   183  GET              /api/insights/leaderboard                        api_insights_leaderboard   [nc/routes/insights.py]
    78  GET              /api/insights/reliability                        api_insights_reliability   [nc/routes/insights.py]
   101  GET              /api/insights/session-stats                      api_insights_session_stats   [nc/routes/insights.py]
   223  GET              /api/insights/storage-by-streamer                api_insights_storage_by_streamer   [nc/routes/insights.py]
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
   259  GET              /api/ops/audit                                   api_ops_audit   [nc/routes/ops.py]
   326  GET              /api/ops/db-stats                                api_ops_db_stats   [nc/routes/ops.py]
   349  GET              /api/ops/disk-breakdown                          api_ops_disk_breakdown   [nc/routes/ops.py]
   205  GET              /api/ops/errors                                  api_ops_errors   [nc/routes/ops.py]
   272  GET              /api/ops/healthcheck                             api_ops_healthcheck   [nc/routes/ops.py]
   501  GET              /api/ops/log-tail                                api_ops_log_tail   [nc/routes/ops.py]
    82  GET              /api/ops/logtail                                 api_ops_logtail   [nc/routes/ops.py]
   170  GET              /api/ops/metrics                                 api_ops_metrics   [nc/routes/ops.py]
   153  GET              /api/ops/resource_history                        api_ops_resource_history   [nc/routes/ops.py]
   387  GET              /api/ops/version                                 api_ops_version   [nc/routes/ops.py]
   238  GET              /api/outcomes                                    api_outcomes   [nc/routes/auskunft.py]
   319  POST             /api/overlay/config                              api_overlay_config   [nc/routes/overlay.py]
   286  POST             /api/overlay/event                               api_overlay_event   [nc/routes/overlay.py]
   174  GET              /api/overlay/state                               api_overlay_state   [nc/routes/overlay.py]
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
   123  POST             /api/tunnel/set                                  api_tunnel_set   [nc/routes/ops.py]
   102  GET              /api/tunnel/status                               api_tunnel_status   [nc/routes/ops.py]
   134  POST             /api/tunnel/test                                 api_tunnel_test   [nc/routes/ops.py]
   115  POST             /api/tunnel/toggle                               api_tunnel_toggle   [nc/routes/ops.py]
   125  GET              /api/twitch/oauth/callback                       api_twitch_oauth_callback   [nc/routes/twitch.py]
    77  POST             /api/twitch/oauth/redirect                       api_twitch_oauth_redirect   [nc/routes/twitch.py]
   101  GET              /api/twitch/oauth/start                          api_twitch_oauth_start   [nc/routes/twitch.py]
    55  GET              /api/twitch/oauth/status                         api_twitch_oauth_status   [nc/routes/twitch.py]
   449  GET              /api/update/backups                              api_update_backups   [nc/routes/ops.py]
   415  GET              /api/update/check                                api_update_check   [nc/routes/ops.py]
   474  POST             /api/update/restart                              api_update_restart   [nc/routes/ops.py]
   454  POST             /api/update/rollback                             api_update_rollback   [nc/routes/ops.py]
   437  POST             /api/update/start                                api_update_start   [nc/routes/ops.py]
   430  GET              /api/update/status                               api_update_status   [nc/routes/ops.py]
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
   136  GET              /overlay/chat                                    overlay_chatbild   [nc/routes/overlay.py]
   151  GET              /overlay/chat.json                               overlay_chatbild_daten   [nc/routes/overlay.py]
```

## Discord-Slash-Commands in discordbot.py (67)

```
  2928  /about                  Ueber diesen Bot
  1323  /ai                     
  2928  /aireset                KI-Kontext zuruecksetzen
  1821  /ask                    
  1456  /assign_role            
  1523  /ban                    
  2886  /botstats               
  2928  /brain                  Brain-Lage: Regeln, Agenten, Empfehlungen
  2928  /bulkadd                Mehrere User auf einmal tracken · a b c
  2928  /cleanup                Alte Aufnahmen aufraeumen
  2182  /clearwarns             
  2844  /clip                   
  2829  /clipoftheweek          
  1969  /clips                  
  2928  /cookies                Cookie-Status — mit 'holen' selbst beziehen · [holen]
  1397  /create_category        
  1350  /create_channel         
  1441  /create_group           
  1412  /create_role            
  1374  /create_voice           
  1695  /daily                  
  2928  /diag                   Vollstaendige Diagnose
  2928  /einnahmen              Einnahmen und Spenden
  1859  /event                  
  1900  /events                 
  2038  /follow                 
  2018  /help                   
  1506  /kick                   
  1667  /leaderboard            
  2928  /live                   Live-Status sofort pruefen · @user
  1956  /livenow                
  2928  /logs                   Letzte Fehler aus dem Log
  2928  /pause                  Tracking pausieren · @user
  1992  /post_test              
  1779  /profile                
  1558  /purge                  
  2928  /quelle                 Stream-Quellen eines Live-Nutzers messen (alle Wege, ffprobe
  2928  /quota                  Speicher-Quota
  1654  /rank                   
  1944  /recstatus              
  1470  /remove_role            
  2928  /report                 Azrael-Sentinel-Wochenreport
  1336  /restream_status        
  2928  /resume                 Tracking fortsetzen · @user
  1484  /set_channel_perms      
  1618  /setup_community        
  1635  /setup_targets          
  1930  /spenden                
  2079  /stats                  
  1295  /status                 
  2928  /stoprec                Laufende Aufnahme sauber beenden · @user
  2213  /streaminfo             
  2928  /summary                Tageszusammenfassung
  2928  /sysres                 System-Ressourcen
  2928  /teststream             Recorder-Selbsttest · @user
  2928  /tiktok                 Profil-Analyse eines TikTok-Accounts · ‹name›
  1537  /timeout                
  2104  /topstreamers           
  2928  /topusers               Top-Streamer nach Aufnahmen
  1195  /track                  
  2928  /track_exact            Exakten Usernamen tracken (ohne Korrektur) · ‹name›
  1308  /tracklist              
  2054  /unfollow               
  2928  /unpause                Auto-pausierte Quelle wieder aktivieren · @user
  1248  /untrack                
  2127  /warn                   
  2162  /warnings               
```

## Discord-Events in discordbot.py (4)

```
  3032  on_member_join
  2989  on_message
  2949  on_raw_reaction_add
  3069  on_ready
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
  2325-2376   _award_xp
  1572-1588   _bereiche_bericht
   569-580    _clip_kopieren
  2541-2570   _clip_week_leader
  2594-2605   _clipoftheweek_loop
   680-733    _clips_einsortieren
  3188-3252   _community_events_loop
   371-380    _dc_abbruch_melden
  2295-2301   _dc_bereit
  2252-2274   _dc_client
   354-368    _dc_fehlerart
  2277-2286   _dc_offen
  2304-2316   _dc_warten
  3292-3327   _disc_automod_check
   487-492    _disc_sprache_setzen
  2379-2427   _discord_ai_automod
   905-947    _discord_automod
  2430-2450   _discord_azrael_reply
  2745-3145   _discord_run_once
   261-338    _discord_start
  1037-1049   _eingabe_satz
   383-437    _ensure_discord_invite
  3151-3185   _ensure_error_channel
   516-529    _ensure_rank_roles
  1158-1172   _ensure_team_roles
  3255-3285   _error_channel_loop
   964-978    _follow_erlaubt
   623-627    _getrackte_nutzer
   957-961    _guard
   838-902    _handle_voice_ai
   495-513    _is_admin
   595-620    _link_video
  2495-2503   _liveboard_loop
   981-983    _name_ungueltig
  1052-1086   _on_level_up
   761-762    _par_chat_id
  2573-2591   _post_clip_of_week
  2506-2524   _post_weekly_digest
   532-558    _provision_base_channels
  1002-1022   _rang_pruefen
   986-999    _rang_satz
  1936-2026   _reg_betrieb
  1591-1684   _reg_community_setup
  1687-1768   _reg_daily_profil
  1851-1923   _reg_events
  2029-2068   _reg_folgen
  1814-1848   _reg_frage
  1282-1338   _reg_info
  1498-1569   _reg_moderation
  1771-1811   _reg_profil
  1432-1495   _reg_rollen
  1341-1429   _reg_server
  1926-1933   _reg_spenden
  2071-2115   _reg_streamer
  2199-2249   _reg_system
  1186-1279   _reg_tracking
  2118-2196   _reg_verwarnungen
  1121-1155   _run_tg_handler
   824-835    _shim_chat_id
  2703-2732   _stern_an_telegram
  2735-2742   _stern_anspruch_zurueck
  2608-2700   _stern_highlight
   178-240    _uebernehmen
   583-592    _umzugsmarken
  2459-2492   _update_liveboard
  1025-1034   _vergabe_pruefen
   810-821    _voice_dauer
   781-788    _voice_max_s
   791-807    _voice_zulassen
  2527-2538   _weekly_digest_loop
   561-566    _ziel_guild
   630-677    _ziele_abgleichen
   742-758    _ziele_sync_loop
   736-739    _ziele_takt_min
   243-246    starte
```

## Top-Level-Symbole in bot.py (633 Funktionen, 4 Klassen)

```
 28064-28086  _abbruch_datenbank_unlesbar
  2987-2988   _abo_key
  3008-3026   _abo_probe_dump
 28188-28204  _abschied_wachen
 28207-28225  _abschluss
 17845-17852  _ad_allowlist
 19008-19014  _agent_for
 19017-19033  _ai_telemetry
 19676-19694  _alert
 23335-23385  _alert_monitor_loop
 20413-20470  _alte_beilagen_einsammeln
 23772-23834  _announce_loop
  3939-3949   _anthropic_key
  3952-3954   _anthropic_model
 11069-11072  _arg_int
  2979-2984   _as_dict
 27749-27758  _async_exc_handler
 19897-19919  _audio_tap_cmd
 20982-21041  _audio_tap_melden
 19933-19957  _audio_tap_sammler
 24107-24156  _aufnahme_an_server
 10453-10490  _aufnahme_beim_stopp_sichern
 20355-20376  _aufnahme_chat_ausklang
 20339-20352  _aufnahme_chat_beginnen
 20498-20519  _aufnahme_chat_dienst
 20723-20795  _aufnahme_chat_einarbeiten
 20334-20336  _aufnahme_chat_modus
 20522-20571  _aufnahme_chat_nachtrag
 20379-20410  _aufnahme_chat_vormerken
 20489-20495  _aufnahme_chat_wecken
 26865-26867  _aufnahme_deckel
 20574-20600  _aufnahme_fertigmachen
 24021-24090  _aufnahme_nach_discord
 10493-10511  _aufnahme_platz_frei
 10378-10423  _aufnahme_verteilen
 28152-28172  _aufnahmen_abschliessen
 28089-28149  _aufraeumen
 25045-25054  _auszeit_gescheitert
 11361-11430  _auth_cookie
 11315-11357  _auth_guard
  2207-2212   _auto_on
 21697-21723  _auto_restream_loop
 15118-15151  _avatar_figur_anwenden
 14717-14730  _avatar_figur_melden
 15080-15115  _avatar_figur_tauschen
 14672-14714  _avatar_frames_laden
 14733-14771  _avatar_mund_laden
 14774-14790  _avatar_mundlage
  1322-1339   _avatar_pfade
 14793-14807  _avatar_satz_fehlt
 14885-14898  _avatar_satz_holen
 14875-14882  _avatar_satz_kennung
 14810-14872  _avatar_satz_laden
 25028-25031  _azrael_angesprochen
 17895-17908  _azrael_brain_kontext
 25167-25187  _azrael_broadcast_reply
 24979-25010  _azrael_chat_reply
 24951-24976  _azrael_chat_should_reply
 25095-25097  _azrael_gate_cfg
  4485-4501   _azrael_ki
 19036-19050  _azrael_live_state
  4504-4527   _azrael_lokal
 25034-25039  _azrael_nur_lesend
 22776-22790  _azrael_overlay_state
 19092-19100  _azrael_persona_kern
 19555-19612  _azrael_proactive_loop
 25013-25025  _azrael_quote
 18856-18912  _azrael_reaction_to_chats
 25100-25107  _azrael_reply_all_chats
  4530-4545   _azrael_schweigt_melden
 24938-24948  _azrael_self_names
 25135-25164  _azrael_send_to
 14633-14669  _azrael_spricht
 15280-15293  _azrael_stimme_stumm
 19056-19089  _azrael_system
 23467-23470  _backup_active
 23548-23561  _backup_loop
  5750-5773   _betreiber_pruefen
 26954-26958  _betrieb
 27822-27831  _brain_crowdsec_snap
 27990-27993  _brain_db_health
 26150-26190  _brain_fragen
 23256-23265  _brain_growth_loop
 11770-11797  _brain_growth_snapshot
  2898-2932   _brain_hint_delay
 27894-27929  _brain_moderation_snap
  7093-7121   _brain_notify
 27996-28018  _brain_recording_snap
 27834-27891  _brain_restream_health
 28021-28034  _brain_tiktok_status_snap
 12611-12632  _browser_push
 14261-14270  _bruecke_leinwand
 15361-15365  _build_restream_cmd
  5776-5803   _can_stop_tracking
  2318-2340   _capture_set_cookies
 13243-13246  _cfg_get
 13249-13251  _cfg_set
 22436-22475  _channel_set_all
 13686-13689  _chat_connected
 13692-13708  _chat_disconnected
 20483-20486  _chat_einarbeiten_async
 19286-19306  _chat_hype
  9869-9899   _chat_is_forum
 25057-25089  _chat_ki_einstufen
 20303-20328  _chat_listener_abbauen
 19309-19321  _chat_meme_pruefen
 10041-10076  _chat_migriert
 10079-10080  _chat_migriert_async
 13722-13724  _chat_sanitize
 13671-13683  _chat_stat
  4357-4369   _check_ai_models_sync
 11965-12008  _classify_pool_anonymity
   941-963    _claude_chat_sync_metered
 11114-11120  _client_ip
 24581-24595  _clip_chat_ass
 23918-23964  _clip_prune
 23967-23977  _clip_recfile_for
 24492-24569  _clip_schneiden
 24598-24604  _clip_should_velocity
 24159-24245  _clip_to_discord
 20684-20689  _clips_abwarten
  4139-4148   _close_ai_session
 25218-25233  _cohost_broadcast
 25203-25204  _cohost_cfg
 25260-25272  _cohost_fire_highlight
 25207-25215  _cohost_gate
 25236-25257  _cohost_highlight
  7473-7534   _cookie_alarm_loop
  2408-2409   _cookie_autofetch_info
  2392-2396   _cookie_autorefresh_info
 27419-27441  _cookie_bezug_loop
 27444-27469  _cookie_bezug_runde
  2295-2299   _cookie_header
 11123-11128  _cookie_sicher
  2421-2435   _cookies_selbst_holen
  4635-4637   _create_index_safe
  7359-7386   _daily_summary_loop
  3465-3490   _darf_ytdlp_nachschlagen
 12779-12800  _dashboard_adresse
 11143-11147  _dashboard_hostnamen
  1604-1634   _dashboard_trackings_umziehen
 24572-24578  _datei_weg
 23309-23332  _db_maintenance_loop
  7309-7356   _db_vacuum_loop
 12803-12812  _deck_intern_url
 17868-17892  _detect_foreign_ad
  1885-1896   _diag_path_owner
 19376-19421  _director_finalize
 20972-20979  _director_for
 19325-19373  _director_mark
 24397-24400  _disc_state_get
 24403-24418  _disc_state_set
 24093-24104  _discord_aufnahme_gilden
 23237-23246  _discord_bot_starten
 23200-23211  _discord_einladung_merken
 23249-23253  _discord_invite
 23214-23234  _discord_kontext
 24358-24394  _discord_live_thread
 19615-19627  _discord_notify
 23172-23197  _discord_ops_alert
 24256-24354  _discord_post_user
 23837-23843  _discord_stop
  7389-7470   _disk_alarm_loop
 27290-27341  _disk_autoclean
 27605-27618  _disk_guard_loop
 14612-14619  _drossel_hoeher
 14608-14609  _drossel_stufe
 14622-14630  _drossel_zuruecksetzen
 12981-12983  _dump_all_threads
 26961-26975  _einstellungen_startzeile
  2467-2548   _ensure_cookie_file_netscape
  9970-9973   _ensure_notify_topic
 12115-12152  _ensure_proxy_ready
  9909-9932   _ensure_topic
   781-783    _env_int
   786-788    _env_int_range
 19660-19673  _event_webhook
 13469-13482  _evolution_loop
  6499-6533   _extract_file_payload
  1586-1601   _fanout_ziele
 28228-28293  _fatal_vom_botteil
 26870-26885  _fd_grenze_anheben
  5318-5328   _fehler_text
 11060-11066  _feld_falsch_handler
 11864-11882  _fetch_proxy_list
 20272-20300  _fetch_tiktok_room_id
   866-869    _ff_cmd
 20697-20720  _ffprobe_masse
 14536-14552  _fifo_schreiber_wecken
 14324-14329  _find_chromium
  3860-3862   _find_external_recorder
  2611-2613   _find_stream_urls
 13292-13317  _fire_webhooks
  8435-8445   _fork_safe
   974-987    _freeai_chat_sync_metered
  4127-4136   _get_ai_session
  8263-8303   _get_live_info
  3308-3315   _get_resolve_semaphore
  9041-9476   _handle_single_tracking
 27074-27076  _hb
 27079-27096  _hb_while
 21950-21961  _healthz_fuer_aufrufer
 27120-27148  _heap_zurueckgeben
 11434-11451  _herkunft_guard
 13736-13738  _highlight_cfg
 13741-13770  _highlight_observe
 12815-12825  _htmlov_basis_url
 14396-14404  _htmlov_bild_schreiben
 14365-14393  _htmlov_dauerbrowser
 14344-14362  _htmlov_screenshot_cmd
 14332-14341  _htmlov_url
 19959-19969  _httpx_proxy
 13325-13337  _in_quiet_hours
 28049-28061  _init_db_oder_abbruch
 28907-28938  _install_fast_eventloop
 12986-13002  _install_faulthandler
 21743-21752  _intel_ensure_schema
 21795-21830  _intel_index_loop
 21764-21779  _intel_index_one
 21755-21761  _intel_semantic
  5728-5748   _is_authorized
  8802-8823   _is_dead
  2107-2114   _is_process_running
  7123-7130   _is_quiet_hours
  1475-1484   _is_upload_window
  5150-5165   _iso
 11131-11140  _ist_lokal
 11043-11056  _json_error_handler
  5985-5996   _kein_handle_text
  4201-4220   _ki_nach_deckwahl
  4278-4287   _ki_rueckfall_melden
  8677-8684   _kick_cluster_gefunden
  8612-8674   _kick_cluster_weiter
  7172-7214   _kick_follower_count
  7156-7159   _kick_slug
  8582-8609   _kick_ws_pause
 28037-28046  _kickmod_boot
 11500-11517  _koerper_guard
 22671-22682  _kokoro_melden
 22685-22699  _kokoro_sagen
 27385-27388  _lagebild_discord_aufnahme
 27398-27402  _lagebild_kick_chat
 27391-27395  _lagebild_overlay
 27405-27407  _lagebild_spendenziel
 27372-27382  _lagebild_upload
 13354-13356  _latest_popularity
  2041-2050   _laufstand
 27560-27602  _laufstand_loop
 26998-27036  _leistung_erheben
  8152-8179   _link_video_senden
  9028-9039   _live_check_frist_melden
  3042-3055   _live_ohne_stream
 21380-21429  _live_react_loop
 21044-21366  _live_react_worker
  3708-3822   _live_status_aufloesen
 18915-18926  _live_transcript_push
 21368-21378  _live_users
 19482-19552  _living_title_loop
 23473-23545  _local_backup_scan
  5084-5113   _lock_update
 11016-11039  _log_5xx
 27039-27071  _log_schleuse_pruefen
   856-863    _log_sicher
 15373-15385  _looks_like_codec_err
 15368-15370  _looks_like_source_expired
  8521-8530   _loop_erholt
  8487-8518   _loop_fehler
 13005-13014  _loop_heartbeat
 26776-26809  _loop_lag_monitor
 26823-26843  _loop_stockung_melden
 26846-26856  _loop_takt_starten
 13017-13090  _loop_watchdog_thread
 18792-18809  _loyalty_add
 18783-18789  _loyalty_get
 18812-18820  _loyalty_top
  5429-5448   _manual_status
  8825-8826   _mark_dead
 12335-12351  _marketing_loop
 25114-25132  _maybe_handle_command
 27704-27728  _maybe_hype_clip
 23887-23915  _meme_klassifizieren
 20603-20605  _meme_reel_an
 20608-20681  _meme_zusammenschnitt
  4622-4627   _migrate_columns
 25402-25413  _mod_is_exempt
 25416-25421  _mod_warn_first
 25424-25427  _mod_warn_text
 13511-13530  _modlog
 13494-13508  _modlog_schreiben
  1125-1127   _multistream_targets
  3493-3529   _nachschlag_ytdlp
  8448-8449   _nc_create_subprocess_exec
  8452-8453   _nc_create_subprocess_shell
 12449-12466  _news_loop
 13553-13555  _normalize_ingest
  2829-2846   _note_check_duration
  9964-9967   _notify_topic_name
  4223-4228   _nur_free
  4231-4235   _nur_free_sync
  4238-4275   _nur_lokal_sync
  3033-3039   _offline_ergebnis
  3532-3555   _ohne_url_melden
 18941-18949  _oracle_memories
 19236-19270  _oracle_memorize
 18952-18965  _oracle_persona
 18934-18938  _oracle_recent_text
 13959-13960  _ov_atomic_write
 13950-13952  _ov_bar
 17773-17785  _ov_clip_text
 13955-13956  _ov_oneline
 14049-14110  _overlay_kanalweit
 22825-22883  _overlay_push
 14278-14321  _overlay_render_size
 14113-14140  _overlay_sendebild_schreiben
 13622-13626  _overlay_session_reset
 22792-22794  _overlay_src_ok
 13969-13981  _overlay_takt
 17855-17865  _own_invites
 19758-19773  _parakeet_melden
 14273-14275  _parse_size
 15345-15354  _pause_avatar_feeder
  7789-7822   _pause_resume_cmd
 14901-14905  _pause_ruht
  2346-2390   _persist_refreshed_cookies
  2249-2281   _pick_checked_pull_proxy
 11197-11212  _pin_auth_value
 11304-11305  _pin_clear_fail
 11268-11271  _pin_global_gesperrt
 11218-11229  _pin_hmac_schluessel
 11274-11281  _pin_locked
 11284-11301  _pin_note_fail
 11232-11256  _pin_ok
 22573-22598  _piper_pick_model
 22702-22770  _piper_say
 13254-13289  _post_json_threaded
 14240-14258  _probe_video_size
  2135-2152   _proc_is_recorder
 12084-12112  _proxy_pool_refresh_loop
  2215-2246   _proxy_report_recording
  9615-9699   _pruef_runde
  9574-9612   _pruefstand_melden
 26905-26916  _pruefung_verworfen
 12971-12973  _prune_stall_dumps
  2412-2418   _pull_proxy_still
 19631-19657  _push_notify
 11520-11522  _pwa_dir
 11933-11950  _quick_validate_proxy
 13320-13322  _quiet_hours_config
 11463-11496  _rate_guard
  3058-3086   _raumsperre_fragen
 18753-18759  _react_warn
  8350-8389   _reap_proc
 11150-11166  _rebinding_melden
 10308-10375  _rec_auto_abschalten
 10255-10305  _rec_frueh_getrennt
 10120-10200  _rec_kategorie_melden
 10203-10252  _rec_totstreak_fortschreiben
  2869-2891   _record_check_outcome
   851-853    _redact_stream_urls
 12011-12081  _refresh_proxy_pool
  2646-2737   _resolve_via_html
  3089-3285   _resolve_via_webcast_api_v2
  3353-3441   _resolve_via_ytdlp
 24670-24763  _resolve_youtube_ingest
  2622-2643   _resolver_stumm
 13605-13616  _restream_active_sources
 14908-15064  _restream_avatar_feeder_start
 15067-15077  _restream_avatar_feeder_stop
 20798-20936  _restream_chat_guardian
 13773-13858  _restream_chat_push
 13935-13945  _restream_chat_push_async
 14555-14572  _restream_chatbild_start
 27932-27987  _restream_durchreicher
 15327-15342  _restream_fueller_cmd
 14407-14533  _restream_html_overlay_start
 14575-14595  _restream_html_overlay_stop
 21681-21694  _restream_liste_abgleichen
 13564-13587  _restream_overlay_files
 21432-21464  _restream_platform_state
 21640-21675  _restream_resume_after_restart
 13889-13906  _restream_soll_schreiben
 13909-13932  _restream_status_schreiben
 15203-15277  _restream_tts_enqueue_wav
 14186-14234  _restream_tts_feeder
 14183-14184  _restream_tts_fifo_path
 15154-15185  _restream_tts_start
 15187-15201  _restream_tts_stop
 21470-21637  _restream_verify_loop
 23438-23450  _retention_loop
 23432-23435  _retention_scan
  2990-2992   _room_is_abo
  6536-6691   _run_ai_call
 13113-13126  _run_async_from_flask
 28896-28904  _run_selfcheck_and_exit
 23453-23464  _s3_client
  8857-8904   _safe_send
  8928-8987   _safe_send_eins
  5392-5408   _sample_net_throughput
 28876-28893  _sc_bericht
 28817-28873  _sc_dienste
 28724-28814  _sc_ki_und_stimme
 28675-28721  _sc_umgebung
  2935-2965   _schedule_next_check
 23388-23429  _scheduler_loop
  4630-4632   _schema_pk
 13129-13134  _scraper_session
 25430-25469  _screen_full
 12511-12548  _sec_headers
  2606-2608   _select_stream_from_data_section
 28585-28672  _selfcheck
  9976-10010  _send_live_notice
  1498-1502   _should_defer_upload
 23980-24018  _shrink_for_discord
 11525-11558  _sicheres_ziel
 23268-23306  _sicherheits_erinnerung_loop
 27625-27642  _sign_health_check
 27645-27664  _sign_health_loop
  5168-5198   _sitzung_bestimmen
 21930-21943  _sparen_lage
  8465-8476   _spawn
 29329-29359  _spawn_from_flask
 26919-26925  _speicher_maps
 26928-26943  _speicher_pflegen
 19971-20269  _start_chat_listener
 26888-26902  _start_gesperrt
 13093-13110  _start_loop_watchdog
 12397-12446  _stats_loop
 12376-12379  _stats_output_path
 12382-12394  _stats_write
 22658-22668  _stimme_laenge
 22610-22624  _stimme_saubern
 22631-22655  _stimme_schon_gesagt
  9555-9571   _storage_cleanup_loop
 27684-27691  _story_for
  3884-3890   _stream_url_expiry
  3892-3897   _stream_url_ttl
 17818-17825  _streamer_persona_get
 23570-23730  _system_backup
 23739-23769  _system_backup_loop
 12931-12949  _task_auf_bot_schleife
 26428-26444  _telegram_befehlsmenue
  8533-8579   _telegram_polling_fehler
 26460-26495  _telegram_starten
  1556-1583   _telegram_ziele
 11885-11924  _test_proxy
 12307-12323  _testpush_resolve_live
 20692-20694  _text_schreiben
  8914-8925   _tg_abgelehnt_melden
  8119-8127   _tg_botname
  8907-8911   _tg_html_modus
  8077-8116   _tg_ki_dialog
 10028-10038  _tg_migriert_laden
 10024-10025  _tg_migriert_pfad
  8828-8849   _tg_sprache_setzen
  9838-9848   _tg_topics_load_into_mem
  9835-9836   _tg_topics_path
  9850-9857   _tg_topics_save
 19427-19455  _titel_setzen
 19458-19479  _titel_verteilen
 11169-11179  _token_ok
  9935-9951   _topic_anlegen
  9860-9867   _topic_forget
 13340-13351  _tracking_max_duration
  4898-4912   _tracking_remove_cleanup
  4929-4941   _tracking_resume_cleanup
  1943-1966   _try_attach_file_handler
 22600-22608  _tts_cleanup
 27344-27364  _tunnel_lage
 27505-27557  _tunnel_wacht_loop
 22101-22152  _twitch_channel_status
 25472-25633  _twitch_chat_loop
 24424-24437  _twitch_clip_versuchen
 25283-25389  _twitch_eventsub_loop
  1687-1707   _upload_queue_abarbeiten
  1534-1554   _upload_queue_add
  1652-1660   _upload_queue_count
  1710-1754   _upload_queue_eintrag
  1504-1508   _upload_queue_load
  1757-1790   _upload_queue_nachher
  1494-1496   _upload_queue_path
  1637-1641   _upload_queue_remove
  1528-1532   _upload_queue_save
  1511-1526   _upload_queue_schreibbar
  1644-1650   _upload_queue_update
 10426-10450  _upload_rest_sichern
  1662-1684   _upload_window_loop
  8323-8330   _uptime_s
 13541-13550  _url_host
  3558-3656   _url_nachschlag
   934-938    _usage_record_claude
 27797-27819  _v37_pause_source
 27761-27771  _v37_restream_restart
 27774-27794  _v37_unpause_source
  8751-8795   _verbindung_verloren
  7254-7298   _viewer_sample_loop
 11308-11311  _wants_html
  8333-8347   _warn_empty_env
 27151-27276  _watchdog_loop
 24910-24918  _wchat_thank_ok
 27472-27502  _werkzeug_wacht_loop
 19699-19737  _whisper_get_model
  8424-8432   _whisper_native_section
 18740-18746  _whisper_pool
 19863-19895  _whisper_segments
 19739-19755  _whisper_stumm
 19776-19860  _whisper_transcribe
 14022-14046  _write_restream_overlay
 13984-14019  _write_restream_overlay_async
 25809-25854  _youtube_api_chat_loop
 22155-22249  _youtube_api_status
 22252-22324  _youtube_channel_status
 25857-26030  _youtube_chat_loop
 24440-24465  _youtube_clip_versuchen
 24769-24782  _youtube_restream_autoconfig
 24785-24809  _youtube_restream_autoconfig_inner
 24879-24907  _youtube_send
 22392-22433  _youtube_set_channel
 24812-24846  _yt_access_token
 24638-24667  _yt_api_get
 25680-25739  _yt_api_nachricht
 25659-25677  _yt_bezahlt
 25745-25806  _yt_chat_lesen
 24849-24867  _yt_live_chat_id
 24875-24876  _yt_sendrate_cfg
 25636-25656  _yt_timeout
  3332-3333   _ytdlp_detect_available
  3348-3350   _ytdlp_einzeln
  3335-3346   _ytdlp_note_result
 12976-12978  _zombie_child_count
  7217-7251   _zuschauer_holen
 26978-26995  _zustand_kennzahlen
  8199-8223   about
  4811-4815   add_ai_log_entry
  5206-5300   add_recording
  4867-4890   add_tracking
  6694-6727   ai
  4378-4477   ai_chat
  4577-4587   ai_history_append
  4589-4594   ai_history_clear
  4566-4575   ai_history_load
  4551-4564   ai_rate_limit_check
  6756-6764   aireset
 19103-19122  azrael_chat
 26035-26138  brain_cmd
  3900-3905   build_recording_cmd
  4893-4896   bulk_add_trackings
  7537-7601   bulkadd
  9702-9818   check_all_trackings
  4944-4956   claim_live_transition
 17911-18672  class KickModerator
 15388-17661  class RestreamManager
  5116-5117   class _AufnahmeLockVerloren
  8687-8748   class _KickClusterSuche
 12195-12237  classify_proxy_anonymity
  6802-6999   cleanup
  5669-5675   cleanup_old_recordings
  5141-5148   clear_recording
 24468-24489  clip_moment
  7664-7740   cookies_cmd
  7743-7786   cookies_datei_cmd
  4858-4864   count_trackings_for_chat
  4798-4809   decide_preferred_recorder
  6194-6341   diag
 26309-26371  einnahmen_cmd
  4759-4775   finish_recording_attempt
  4917-4919   get_all_active_trackings
  5302-5305   get_all_recordings
  4737-4740   get_archive_entry
  2452-2457   get_cookie_health
  5372-5378   get_event_log
  4782-4796   get_last_recording_attempt
  3659-3701   get_live_status
  5383-5386   get_priority_poll_interval
  4777-4780   get_recent_recording_attempts
  5307-5310   get_recording_by_id
  4067-4096   get_redis
  5663-5667   get_storage_stats
  5422-5424   get_tiktok_status_distribution
  4958-4967   get_tracking_state
  4914-4915   get_trackings_for_group
 10514-10982  handle_recording_finished
 26420-26425  hilfe_cmd
  4645-4710   init_db
  5945-5983   live
  8990-9020   live_check_worker
  4151-4198   llm_chat
  4308-4349   llm_chat_sync
  4293-4305   llm_list_models
  5331-5364   log_event
  2069-2102   log_recording_failure
  7936-7993   logs_cmd
 28296-28575  main
  6730-6753   on_ai_media
  8070-8074   on_ai_reply
  8182-8196   on_azrael_mention
  8228-8258   on_callback
 10083-10101  on_chat_migration
  8136-8149   on_link_video
 19128-19233  oracle_handle
  7825-7828   pause_tracking
  5718-5723   profile_keyboard
  5898-5942   quelle
  7887-7933   quota
  9478-9552   reaper_loop
  5418-5420   record_tiktok_status
  6769-6799   recstatus
  4098-4106   redis_get_json
  4109-4115   redis_set_json
 26447-26457  report_cmd
 12240-12242  report_proxy_result
  2740-2782   resolve_tiktok_live_stream
  7831-7834   resume_tracking
 26498-26756  run_bot
 12828-12922  run_flask
  4818-4824   save_tiktok_check
  5120-5139   set_recording_file
  4922-4926   set_tracking_paused
 26405-26417  spenden_cmd
 10107-10118  split_and_send_video
  5808-5850   start
  4743-4757   start_recording_attempt
  7002-7040   stats
  5587-5640   stop_manual_recording
  7837-7884   stoprec
  7141-7149   summary_cmd
  7996-8067   sysres
  6343-6487   teststream
  5852-5893   tiktok
  7604-7661   topusers
  6031-6093   track
  5999-6028   track_exact
  6125-6192   tracklist
  5451-5585   trigger_manual_recording
  5046-5081   try_acquire_recording_lock
 26374-26402  unpause_cmd
  6095-6123   untrack
 26193-26306  update_cmd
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
dbgesundheit.py        erreichbar, groesse_b, messen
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
ffmpeg_filters.py      anzeige_groesse, avatar_kette, chat_kasten, chat_umbruch_w, chat_zeilen, drawtext_chain, leinwand, panel_takt, studio_chain, studio_masse
ffver.py               parse_version
fifoschreiber.py       ist_fifo, schreiben, takt_weiter, wieder_oeffnen
filepayload.py         classify_downloaded, size_reject
flapguard.py           class FlapConfig, class FlapUrteil, class FlapWatch
fmt.py                 fmt_duration, fmt_size_mb, pre_table, utc_clock
forkriegel.py          class Vortritt
freeai.py              abhilfe, alive_sync, bases_status, chat, chat_stream, chat_sync, configure, diagnose, dienstmeldung, katalog_kennt, last_errors, list_models_sync, stream_haeppchen, stream_rest
fremdantwort.py        class ApiFehler, dauer, grund, lesen, objekt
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
mariadbrestore.py      benutzbar, class Abgebrochen, class Klient, ist_mariadb_dump, tabellen_im_dump, wiederherstellen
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
news.py                abgelehnt, absaetze, aktive_agenten, azrael_creator_take, build_items, class NewsConfig, class NewsState, collect_facts, config, configure, creator_activity, creator_dossier_generate, creator_facts_line, enabled, generate, item_id, merge, output_path, phrase, phrase_impl, read_items, render_json, should_generate, state, state_save, write_items
notes.py               add_annotation, delete_annotation, set_recording_note, set_tracking_notes, toggle_bookmark
oauthpage.py           kick, twitch
oauthredirect.py       configure, public_base_url, redirect_env, redirect_public, redirect_source, redirect_uri
oeffentlichestats.py   configure, public_stats
outcomes.py            get_outcome_breakdown
overlaybrowser.py      browser_cmd, class Dauerbrowser, class OverlayBrowserFehler, class SeiteNichtErreichbar, fifo_schreiben, gruppe_befund, lage, png_vollstaendig, schrittbetrieb, teilen
overlayeinst.py        laden, lesen, setzen, zustand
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
restreamcfg.py         active_platforms, aktiv, bruecke, bruecke_luecke, bruecke_offline, chat_src_ok, dauersendung, discord_invite, enabled, fueller_ruhe, ingest, key_gesetzt, kick_channel_url, overlay, pause_avatar, pause_titel, stall_timeout, verify, verify_karenz, verify_misses, verify_takt, yt_oauth_configured, ziel
restreamcmd.py         avatar_setzen, build, chat_kasten, configure, drossel_avatar_aus, drossel_bitrate, drossel_canvas, drossel_fps, drossel_preset, drossel_zusatz, fueller, quell_eingang, schriftart, x264_feinheit, zubringer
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
sicherungspruefung.py  archiv_lesbar, class DumpFehler, client_schalter, dump_vollstaendig, mysqldump, pruefen, schwaerzen, tls_rat
sitzungsschluessel.py  laden, pin_schluessel
speicherpflege.py      abgelaufene_weg, alte_stempel_weg, groessen
spendeninfo.py         krypto, paypal, paypal_url, stand, text
spendenziel.py         eingang, fenster_start, ist_monatlich, stand, summe, zeitraum, ziel_eur
sqldialekt.py          bei_konflikt
sqlguard.py            abbruch_nach, check_readonly, frist_ueberschritten, frist_unbekannt, mariadb_mit_frist, normalize, with_limit
sqlutil.py             seit_iso, zeitfenster_literal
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
zeitplan.py            faellig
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
