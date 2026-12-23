# NIGHTCRAWLER — Navigationskarte

Erzeugt von `python tools/ncpatch.py map`. Nach jeder Änderung an
Routen, Slash-Commands oder Top-Level-Funktionen neu erzeugen.
Zahlen sind Zeilennummern für `ncpatch show` / `ncpatch sym`.

## Flask-Routen in bot.py (34)

```
 11687  GET              /                                                dashboard
 13205  GET              /api/abo/status                                  api_abo_status
 13186  DELETE           /api/annotations/<int:aid>                       api_annotation_delete
 12304  GET              /api/automation/status                           api_automation_status
 12326  POST             /api/automation/toggle                           api_automation_toggle
 22574  GET              /api/channel/categories                          api_channel_categories
 22580  POST             /api/channel/set                                 api_channel_set
 22423  GET              /api/channels/status                             api_channels_status
 22131  GET/DELETE       /api/clip/<fn>                                   api_clip_file
 22114  GET              /api/clips                                       api_clips
 22160  POST/DELETE      /api/clips/clear                                 api_clips_clear
 22060  GET              /api/debug/threads                               api_debug_threads
 13191  GET              /api/events                                      api_events
 12682  GET              /api/events/stream                               api_events_stream
 12541  GET              /api/health                                      api_health
 22091  POST             /api/highlights/config                           api_highlights_config
 11617  POST             /api/login                                       dashboard_login_submit
 13423  GET/POST         /api/notifications/quiet-hours                   api_quiet_hours
 12611  GET              /api/notify/status                               api_notify_status
 12622  POST             /api/notify/test                                 api_notify_test
 13259  GET              /api/proxy/heatmap                               api_proxy_heatmap
 13236  GET              /api/proxy/trend                                 api_proxy_trend
 22178  GET              /api/tts/<fn>                                    api_tts_file
 23004  GET              /api/upload_window                               api_upload_window
 12784  GET              /archive/<int:eid>/download                      archive_download
 12810  GET              /download/<int:recording_id>                     download
 12743  GET              /health                                          health
 21929  GET              /healthz                                         healthz
 11608  GET              /login                                           dashboard_login_page
 11642  GET              /logout                                          dashboard_logout
 11649  GET              /manifest.webmanifest                            pwa_manifest
 22985  GET              /overlay                                         overlay_page
 11673  GET              /pwa-icon-<variant>.png                          pwa_icon
 11659  GET              /sw.js                                           pwa_service_worker
```

## Flask-Routen in Blueprints, nc/routes/ (366)

```
   195  GET              /api/active-recordings                           api_active_recordings   [nc/routes/auskunft.py]
   426  GET              /api/activity-pulse                              api_activity_pulse   [nc/routes/auskunft.py]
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
   549  GET              /api/archive                                     api_archive   [nc/routes/archive.py]
   828  DELETE           /api/archive/<int:eid>                           api_archive_delete   [nc/routes/archive.py]
   695  POST             /api/archive/<int:eid>/rename                    api_archive_rename   [nc/routes/archive.py]
   678  POST             /api/archive/bulk-delete                         api_archive_bulk_delete   [nc/routes/archive.py]
   670  GET              /api/archive/check                               api_archive_check   [nc/routes/archive.py]
   483  GET              /api/archive/duplicates                          api_archive_duplicates   [nc/routes/archive.py]
   499  POST             /api/archive/duplicates/delete                   api_archive_duplicates_delete   [nc/routes/archive.py]
   879  POST             /api/archive/index/<int:rid>                     api_archive_index_one   [nc/routes/archive.py]
   401  GET              /api/archive/scan                                api_archive_scan   [nc/routes/archive.py]
   432  POST             /api/archive/scan/adopt                          api_archive_scan_adopt   [nc/routes/archive.py]
   842  GET              /api/archive/search                              api_archive_search   [nc/routes/archive.py]
   863  GET              /api/archive/status                              api_archive_status   [nc/routes/archive.py]
   729  POST             /api/archive/upload                              api_archive_upload   [nc/routes/archive.py]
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
   403  GET              /api/bandwidth/live                              api_bandwidth_live   [nc/routes/auskunft.py]
   534  GET              /api/beobachtung/dienste                         api_beobachtung_dienste   [nc/routes/beobachtung.py]
   527  GET              /api/beobachtung/lage                            api_beobachtung_lage   [nc/routes/beobachtung.py]
   549  POST             /api/beobachtung/steuern                         api_beobachtung_steuern   [nc/routes/beobachtung.py]
   380  GET              /api/bookmarks                                   api_bookmarks_list   [nc/routes/auskunft.py]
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
   447  GET              /api/community/stats                             api_community_stats   [nc/routes/auskunft.py]
   561  POST             /api/config/restore                              api_config_restore   [nc/routes/settings.py]
   533  GET              /api/config/snapshot                             api_config_snapshot   [nc/routes/settings.py]
   258  GET              /api/cookies/age                                 api_cookies_age   [nc/routes/settings.py]
   193  POST             /api/cookies/bereinigen                          api_cookies_bereinigen   [nc/routes/settings.py]
   138  POST             /api/cookies/fetch                               api_cookies_fetch   [nc/routes/settings.py]
    75  GET              /api/cookies/health                              api_cookies_health   [nc/routes/settings.py]
    82  POST             /api/cookies/update                              api_cookies_update   [nc/routes/settings.py]
   500  GET              /api/data/export                                 api_data_export   [nc/routes/auskunft.py]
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
   398  GET              /api/forecast/storage                            api_forecast_storage   [nc/routes/auskunft.py]
   297  GET              /api/freeai/status                               api_freeai_status   [nc/routes/auskunft.py]
    37  GET              /api/health-score                                api_health_score   [nc/routes/health.py]
   418  GET              /api/heatmap/lives/<username>                    api_heatmap_lives   [nc/routes/auskunft.py]
   413  GET              /api/heatmap/recordings                          api_heatmap_recordings   [nc/routes/auskunft.py]
   489  GET              /api/highlights                                  api_highlights   [nc/routes/auskunft.py]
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
   432  GET              /api/loyalty/leaderboard                         api_loyalty_leaderboard   [nc/routes/auskunft.py]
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
    82  GET              /api/recordings/<int:rid>/ausschnitt             api_recording_ausschnitt   [nc/routes/suche.py]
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
    66  GET              /api/recordings/<int:rid>/text                   api_recording_text   [nc/routes/suche.py]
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
   460  GET              /api/shield/stats                                api_shield_stats   [nc/routes/auskunft.py]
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
    41  GET              /api/suche                                       api_suche   [nc/routes/suche.py]
   219  GET              /api/summary/preview                             api_summary_preview   [nc/routes/auskunft.py]
    75  GET              /api/system                                      api_system   [nc/routes/systemlage.py]
   117  GET              /api/system-resources                            api_system_resources   [nc/routes/health.py]
   179  GET              /api/system/check_timing                         api_check_timing   [nc/routes/systemlage.py]
   119  GET              /api/system/config_drift                         api_config_drift   [nc/routes/systemlage.py]
   142  GET              /api/system/config_snapshot                      api_system_config_snapshot   [nc/routes/systemlage.py]
   242  GET              /api/system/preflight                            api_system_preflight   [nc/routes/systemlage.py]
   106  GET              /api/system/preflight_history                    api_system_preflight_history   [nc/routes/systemlage.py]
   379  GET              /api/system/resilience                           api_system_resilience   [nc/routes/systemlage.py]
   393  GET              /api/tags                                        api_tags_list   [nc/routes/auskunft.py]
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

## Discord-Slash-Commands in discordbot.py (68)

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
  2928  /suche                  In allen Aufnahmen suchen: Gesagtes, Chat, Notizen · ‹worte›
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

## Top-Level-Symbole in bot.py (637 Funktionen, 4 Klassen)

```
 28159-28181  _abbruch_datenbank_unlesbar
  2989-2990   _abo_key
  3010-3028   _abo_probe_dump
 28283-28299  _abschied_wachen
 28302-28320  _abschluss
 17891-17898  _ad_allowlist
 19064-19070  _agent_for
 19073-19089  _ai_telemetry
 19732-19750  _alert
 23430-23480  _alert_monitor_loop
 20474-20531  _alte_beilagen_einsammeln
 23867-23929  _announce_loop
  3941-3951   _anthropic_key
  3954-3956   _anthropic_model
 11115-11118  _arg_int
  2981-2986   _as_dict
 27844-27853  _async_exc_handler
 19955-19977  _audio_tap_cmd
 21043-21102  _audio_tap_melden
 19991-20015  _audio_tap_sammler
 24202-24251  _aufnahme_an_server
 10499-10536  _aufnahme_beim_stopp_sichern
 20416-20437  _aufnahme_chat_ausklang
 20397-20413  _aufnahme_chat_beginnen
 20559-20580  _aufnahme_chat_dienst
 20784-20856  _aufnahme_chat_einarbeiten
 20392-20394  _aufnahme_chat_modus
 20583-20632  _aufnahme_chat_nachtrag
 20440-20471  _aufnahme_chat_vormerken
 20550-20556  _aufnahme_chat_wecken
 26960-26962  _aufnahme_deckel
 20635-20661  _aufnahme_fertigmachen
 24116-24185  _aufnahme_nach_discord
 10539-10557  _aufnahme_platz_frei
 10424-10469  _aufnahme_verteilen
 28247-28267  _aufnahmen_abschliessen
 28184-28244  _aufraeumen
 25140-25149  _auszeit_gescheitert
 11407-11476  _auth_cookie
 11361-11403  _auth_guard
  2209-2214   _auto_on
 21760-21786  _auto_restream_loop
 15164-15197  _avatar_figur_anwenden
 14763-14776  _avatar_figur_melden
 15126-15161  _avatar_figur_tauschen
 14718-14760  _avatar_frames_laden
 14779-14817  _avatar_mund_laden
 14820-14836  _avatar_mundlage
  1324-1341   _avatar_pfade
 14839-14853  _avatar_satz_fehlt
 14931-14944  _avatar_satz_holen
 14921-14928  _avatar_satz_kennung
 14856-14918  _avatar_satz_laden
 25123-25126  _azrael_angesprochen
 17941-17954  _azrael_brain_kontext
 25262-25282  _azrael_broadcast_reply
 25074-25105  _azrael_chat_reply
 25046-25071  _azrael_chat_should_reply
 25190-25192  _azrael_gate_cfg
  4487-4503   _azrael_ki
 19092-19106  _azrael_live_state
  4506-4529   _azrael_lokal
 25129-25134  _azrael_nur_lesend
 22871-22885  _azrael_overlay_state
 19148-19156  _azrael_persona_kern
 19611-19668  _azrael_proactive_loop
 25108-25120  _azrael_quote
 18902-18958  _azrael_reaction_to_chats
 25195-25202  _azrael_reply_all_chats
  4532-4547   _azrael_schweigt_melden
 25033-25043  _azrael_self_names
 25230-25259  _azrael_send_to
 14679-14715  _azrael_spricht
 15326-15339  _azrael_stimme_stumm
 19112-19145  _azrael_system
 23562-23565  _backup_active
 23643-23656  _backup_loop
  5772-5795   _betreiber_pruefen
 27049-27053  _betrieb
 27917-27926  _brain_crowdsec_snap
 28085-28088  _brain_db_health
 26245-26285  _brain_fragen
 23351-23360  _brain_growth_loop
 11816-11843  _brain_growth_snapshot
  2900-2934   _brain_hint_delay
 27989-28024  _brain_moderation_snap
  7115-7143   _brain_notify
 28091-28113  _brain_recording_snap
 27929-27986  _brain_restream_health
 28116-28129  _brain_tiktok_status_snap
 12657-12678  _browser_push
 14307-14316  _bruecke_leinwand
 15407-15411  _build_restream_cmd
  5798-5825   _can_stop_tracking
  2320-2342   _capture_set_cookies
 13289-13292  _cfg_get
 13295-13297  _cfg_set
 22531-22570  _channel_set_all
 13732-13735  _chat_connected
 13738-13754  _chat_disconnected
 20544-20547  _chat_einarbeiten_async
 19342-19362  _chat_hype
  9915-9945   _chat_is_forum
 25152-25184  _chat_ki_einstufen
 20361-20386  _chat_listener_abbauen
 19365-19377  _chat_meme_pruefen
 10087-10122  _chat_migriert
 10125-10126  _chat_migriert_async
 13768-13770  _chat_sanitize
 13717-13729  _chat_stat
  4359-4371   _check_ai_models_sync
 12011-12054  _classify_pool_anonymity
   943-965    _claude_chat_sync_metered
 11160-11166  _client_ip
 24676-24690  _clip_chat_ass
 24013-24059  _clip_prune
 24062-24072  _clip_recfile_for
 24587-24664  _clip_schneiden
 24693-24699  _clip_should_velocity
 24254-24340  _clip_to_discord
 20745-20750  _clips_abwarten
  4141-4150   _close_ai_session
 25313-25328  _cohost_broadcast
 25298-25299  _cohost_cfg
 25355-25367  _cohost_fire_highlight
 25302-25310  _cohost_gate
 25331-25352  _cohost_highlight
  7495-7556   _cookie_alarm_loop
  2410-2411   _cookie_autofetch_info
  2394-2398   _cookie_autorefresh_info
 27514-27536  _cookie_bezug_loop
 27539-27564  _cookie_bezug_runde
  2297-2301   _cookie_header
 11169-11174  _cookie_sicher
  2423-2437   _cookies_selbst_holen
  4637-4639   _create_index_safe
  7381-7408   _daily_summary_loop
  3467-3492   _darf_ytdlp_nachschlagen
 12825-12846  _dashboard_adresse
 11189-11193  _dashboard_hostnamen
  1606-1636   _dashboard_trackings_umziehen
 24667-24673  _datei_weg
 23404-23427  _db_maintenance_loop
  7331-7378   _db_vacuum_loop
 12849-12858  _deck_intern_url
 17914-17938  _detect_foreign_ad
  1887-1898   _diag_path_owner
 19432-19477  _director_finalize
 21033-21040  _director_for
 19381-19429  _director_mark
 24492-24495  _disc_state_get
 24498-24513  _disc_state_set
 24188-24199  _discord_aufnahme_gilden
 23332-23341  _discord_bot_starten
 23295-23306  _discord_einladung_merken
 23344-23348  _discord_invite
 23309-23329  _discord_kontext
 24453-24489  _discord_live_thread
 19671-19683  _discord_notify
 23267-23292  _discord_ops_alert
 24351-24449  _discord_post_user
 23932-23938  _discord_stop
  7411-7492   _disk_alarm_loop
 27385-27436  _disk_autoclean
 27700-27713  _disk_guard_loop
 14658-14665  _drossel_hoeher
 14654-14655  _drossel_stufe
 14668-14676  _drossel_zuruecksetzen
 13027-13029  _dump_all_threads
 27056-27070  _einstellungen_startzeile
  2469-2550   _ensure_cookie_file_netscape
 10016-10019  _ensure_notify_topic
 12161-12198  _ensure_proxy_ready
  9955-9978   _ensure_topic
   783-785    _env_int
   788-790    _env_int_range
 19716-19729  _event_webhook
 13515-13528  _evolution_loop
  6521-6555   _extract_file_payload
  1588-1603   _fanout_ziele
 28323-28388  _fatal_vom_botteil
 26965-26980  _fd_grenze_anheben
  5340-5350   _fehler_text
 11106-11112  _feld_falsch_handler
 11910-11928  _fetch_proxy_list
 20330-20358  _fetch_tiktok_room_id
   868-871    _ff_cmd
 20758-20781  _ffprobe_masse
 14582-14598  _fifo_schreiber_wecken
 14370-14375  _find_chromium
  3862-3864   _find_external_recorder
  2613-2615   _find_stream_urls
 13338-13363  _fire_webhooks
  8481-8491   _fork_safe
   976-989    _freeai_chat_sync_metered
 18975-18982  _gesprochen_notieren
  4129-4138   _get_ai_session
  8309-8349   _get_live_info
  3310-3317   _get_resolve_semaphore
  9087-9522   _handle_single_tracking
 27169-27171  _hb
 27174-27191  _hb_while
 22045-22056  _healthz_fuer_aufrufer
 27215-27243  _heap_zurueckgeben
 11480-11497  _herkunft_guard
 13782-13784  _highlight_cfg
 13787-13816  _highlight_observe
 12861-12871  _htmlov_basis_url
 14442-14450  _htmlov_bild_schreiben
 14411-14439  _htmlov_dauerbrowser
 14390-14408  _htmlov_screenshot_cmd
 14378-14387  _htmlov_url
 20017-20027  _httpx_proxy
 13371-13383  _in_quiet_hours
 28144-28156  _init_db_oder_abbruch
 29002-29033  _install_fast_eventloop
 13032-13048  _install_faulthandler
 21806-21815  _intel_ensure_schema
 21894-21925  _intel_index_loop
 21827-21844  _intel_index_one
 21860-21891  _intel_index_runde
 21818-21824  _intel_semantic
  5750-5770   _is_authorized
  8848-8869   _is_dead
  2109-2116   _is_process_running
  7145-7152   _is_quiet_hours
  1477-1486   _is_upload_window
  5152-5167   _iso
 11177-11186  _ist_lokal
 11089-11102  _json_error_handler
  6007-6018   _kein_handle_text
  4203-4222   _ki_nach_deckwahl
  4280-4289   _ki_rueckfall_melden
  8723-8730   _kick_cluster_gefunden
  8658-8720   _kick_cluster_weiter
  7194-7236   _kick_follower_count
  7178-7181   _kick_slug
  8628-8655   _kick_ws_pause
 28132-28141  _kickmod_boot
 11546-11563  _koerper_guard
 22766-22777  _kokoro_melden
 22780-22794  _kokoro_sagen
 27480-27483  _lagebild_discord_aufnahme
 27493-27497  _lagebild_kick_chat
 27486-27490  _lagebild_overlay
 27500-27502  _lagebild_spendenziel
 27467-27477  _lagebild_upload
 13400-13402  _latest_popularity
  2043-2052   _laufstand
 27655-27697  _laufstand_loop
 27093-27131  _leistung_erheben
  8198-8225   _link_video_senden
  9074-9085   _live_check_frist_melden
  3044-3057   _live_ohne_stream
 21443-21492  _live_react_loop
 21105-21429  _live_react_worker
  3710-3824   _live_status_aufloesen
 18961-18972  _live_transcript_push
 21431-21441  _live_users
 19538-19608  _living_title_loop
 23568-23640  _local_backup_scan
  5086-5115   _lock_update
 11062-11085  _log_5xx
 27134-27166  _log_schleuse_pruefen
   858-865    _log_sicher
 15419-15431  _looks_like_codec_err
 15414-15416  _looks_like_source_expired
  8567-8576   _loop_erholt
  8533-8564   _loop_fehler
 13051-13060  _loop_heartbeat
 26871-26904  _loop_lag_monitor
 26918-26938  _loop_stockung_melden
 26941-26951  _loop_takt_starten
 13063-13136  _loop_watchdog_thread
 18838-18855  _loyalty_add
 18829-18835  _loyalty_get
 18858-18866  _loyalty_top
  5451-5470   _manual_status
  8871-8872   _mark_dead
 12381-12397  _marketing_loop
 25209-25227  _maybe_handle_command
 27799-27823  _maybe_hype_clip
 23982-24010  _meme_klassifizieren
 20664-20666  _meme_reel_an
 20669-20742  _meme_zusammenschnitt
  4624-4629   _migrate_columns
 25497-25508  _mod_is_exempt
 25511-25516  _mod_warn_first
 25519-25522  _mod_warn_text
 13557-13576  _modlog
 13540-13554  _modlog_schreiben
  1127-1129   _multistream_targets
  3495-3531   _nachschlag_ytdlp
  8494-8495   _nc_create_subprocess_exec
  8498-8499   _nc_create_subprocess_shell
 12495-12512  _news_loop
 13599-13601  _normalize_ingest
  2831-2848   _note_check_duration
 10010-10013  _notify_topic_name
  4225-4230   _nur_free
  4233-4237   _nur_free_sync
  4240-4277   _nur_lokal_sync
  3035-3041   _offline_ergebnis
  3534-3557   _ohne_url_melden
 18997-19005  _oracle_memories
 19292-19326  _oracle_memorize
 19008-19021  _oracle_persona
 18990-18994  _oracle_recent_text
 14005-14006  _ov_atomic_write
 13996-13998  _ov_bar
 17819-17831  _ov_clip_text
 14001-14002  _ov_oneline
 14095-14156  _overlay_kanalweit
 22920-22978  _overlay_push
 14324-14367  _overlay_render_size
 14159-14186  _overlay_sendebild_schreiben
 13668-13672  _overlay_session_reset
 22887-22889  _overlay_src_ok
 14015-14027  _overlay_takt
 17901-17911  _own_invites
 19814-19829  _parakeet_melden
 14319-14321  _parse_size
 15391-15400  _pause_avatar_feeder
  7835-7868   _pause_resume_cmd
 14947-14951  _pause_ruht
  2348-2392   _persist_refreshed_cookies
  2251-2283   _pick_checked_pull_proxy
 11243-11258  _pin_auth_value
 11350-11351  _pin_clear_fail
 11314-11317  _pin_global_gesperrt
 11264-11275  _pin_hmac_schluessel
 11320-11327  _pin_locked
 11330-11347  _pin_note_fail
 11278-11302  _pin_ok
 22668-22693  _piper_pick_model
 22797-22865  _piper_say
 13300-13335  _post_json_threaded
 14286-14304  _probe_video_size
  2137-2154   _proc_is_recorder
 12130-12158  _proxy_pool_refresh_loop
  2217-2248   _proxy_report_recording
  9661-9745   _pruef_runde
  9620-9658   _pruefstand_melden
 27000-27011  _pruefung_verworfen
 13017-13019  _prune_stall_dumps
  2414-2420   _pull_proxy_still
 19687-19713  _push_notify
 11566-11568  _pwa_dir
 11979-11996  _quick_validate_proxy
 13366-13368  _quiet_hours_config
 11509-11542  _rate_guard
  3060-3088   _raumsperre_fragen
 18799-18805  _react_warn
  8396-8435   _reap_proc
 11196-11212  _rebinding_melden
 10354-10421  _rec_auto_abschalten
 10301-10351  _rec_frueh_getrennt
 10166-10246  _rec_kategorie_melden
 10249-10298  _rec_totstreak_fortschreiben
  2871-2893   _record_check_outcome
   853-855    _redact_stream_urls
 12057-12127  _refresh_proxy_pool
  2648-2739   _resolve_via_html
  3091-3287   _resolve_via_webcast_api_v2
  3355-3443   _resolve_via_ytdlp
 24765-24858  _resolve_youtube_ingest
  2624-2645   _resolver_stumm
 13651-13662  _restream_active_sources
 14954-15110  _restream_avatar_feeder_start
 15113-15123  _restream_avatar_feeder_stop
 20859-20997  _restream_chat_guardian
 13819-13904  _restream_chat_push
 13981-13991  _restream_chat_push_async
 14601-14618  _restream_chatbild_start
 28027-28082  _restream_durchreicher
 15373-15388  _restream_fueller_cmd
 14453-14579  _restream_html_overlay_start
 14621-14641  _restream_html_overlay_stop
 21744-21757  _restream_liste_abgleichen
 13610-13633  _restream_overlay_files
 21495-21527  _restream_platform_state
 21703-21738  _restream_resume_after_restart
 13935-13952  _restream_soll_schreiben
 13955-13978  _restream_status_schreiben
 15249-15323  _restream_tts_enqueue_wav
 14232-14280  _restream_tts_feeder
 14229-14230  _restream_tts_fifo_path
 15200-15231  _restream_tts_start
 15233-15247  _restream_tts_stop
 21533-21700  _restream_verify_loop
 23533-23545  _retention_loop
 23527-23530  _retention_scan
  2992-2994   _room_is_abo
  6558-6713   _run_ai_call
 13159-13172  _run_async_from_flask
 28991-28999  _run_selfcheck_and_exit
 23548-23559  _s3_client
  8903-8950   _safe_send
  8974-9033   _safe_send_eins
  5414-5430   _sample_net_throughput
 28971-28988  _sc_bericht
 28912-28968  _sc_dienste
 28819-28909  _sc_ki_und_stimme
 28770-28816  _sc_umgebung
  2937-2967   _schedule_next_check
 23483-23524  _scheduler_loop
  4632-4634   _schema_pk
 13175-13180  _scraper_session
 25525-25564  _screen_full
 12557-12594  _sec_headers
  2608-2610   _select_stream_from_data_section
 28680-28767  _selfcheck
 10022-10056  _send_live_notice
  1500-1504   _should_defer_upload
 24075-24113  _shrink_for_discord
 11571-11604  _sicheres_ziel
 23363-23401  _sicherheits_erinnerung_loop
 27720-27737  _sign_health_check
 27740-27759  _sign_health_loop
  5170-5200   _sitzung_bestimmen
 22025-22038  _sparen_lage
  8511-8522   _spawn
 29424-29454  _spawn_from_flask
 27014-27020  _speicher_maps
 27023-27038  _speicher_pflegen
 20029-20327  _start_chat_listener
 26983-26997  _start_gesperrt
 13139-13156  _start_loop_watchdog
 12443-12492  _stats_loop
 12422-12425  _stats_output_path
 12428-12440  _stats_write
 22753-22763  _stimme_laenge
 22705-22719  _stimme_saubern
 22726-22750  _stimme_schon_gesagt
  9601-9617   _storage_cleanup_loop
 27779-27786  _story_for
  3886-3892   _stream_url_expiry
  3894-3899   _stream_url_ttl
 17864-17871  _streamer_persona_get
 23665-23825  _system_backup
 23834-23864  _system_backup_loop
 12977-12995  _task_auf_bot_schleife
 26523-26539  _telegram_befehlsmenue
  8579-8625   _telegram_polling_fehler
 26555-26590  _telegram_starten
  1558-1585   _telegram_ziele
 11931-11970  _test_proxy
 12353-12369  _testpush_resolve_live
 20753-20755  _text_schreiben
  8960-8971   _tg_abgelehnt_melden
  8165-8173   _tg_botname
  8953-8957   _tg_html_modus
  8123-8162   _tg_ki_dialog
 10074-10084  _tg_migriert_laden
 10070-10071  _tg_migriert_pfad
  8874-8895   _tg_sprache_setzen
  9884-9894   _tg_topics_load_into_mem
  9881-9882   _tg_topics_path
  9896-9903   _tg_topics_save
 19483-19511  _titel_setzen
 19514-19535  _titel_verteilen
 11215-11225  _token_ok
  9981-9997   _topic_anlegen
  9906-9913   _topic_forget
 13386-13397  _tracking_max_duration
  4900-4914   _tracking_remove_cleanup
  4931-4943   _tracking_resume_cleanup
  1945-1968   _try_attach_file_handler
 22695-22703  _tts_cleanup
 27439-27459  _tunnel_lage
 27600-27652  _tunnel_wacht_loop
 22196-22247  _twitch_channel_status
 25567-25728  _twitch_chat_loop
 24519-24532  _twitch_clip_versuchen
 25378-25484  _twitch_eventsub_loop
  1689-1709   _upload_queue_abarbeiten
  1536-1556   _upload_queue_add
  1654-1662   _upload_queue_count
  1712-1756   _upload_queue_eintrag
  1506-1510   _upload_queue_load
  1759-1792   _upload_queue_nachher
  1496-1498   _upload_queue_path
  1639-1643   _upload_queue_remove
  1530-1534   _upload_queue_save
  1513-1528   _upload_queue_schreibbar
  1646-1652   _upload_queue_update
 10472-10496  _upload_rest_sichern
  1664-1686   _upload_window_loop
  8369-8376   _uptime_s
 13587-13596  _url_host
  3560-3658   _url_nachschlag
   936-940    _usage_record_claude
 27892-27914  _v37_pause_source
 27856-27866  _v37_restream_restart
 27869-27889  _v37_unpause_source
  8797-8841   _verbindung_verloren
  7276-7320   _viewer_sample_loop
  5203-5217   _volltext_ablegen
 11354-11357  _wants_html
  8379-8393   _warn_empty_env
 27246-27371  _watchdog_loop
 25005-25013  _wchat_thank_ok
 27567-27597  _werkzeug_wacht_loop
 19755-19793  _whisper_get_model
  8470-8478   _whisper_native_section
 18786-18792  _whisper_pool
 19919-19953  _whisper_segments
 19795-19811  _whisper_stumm
 19832-19916  _whisper_transcribe
 14068-14092  _write_restream_overlay
 14030-14065  _write_restream_overlay_async
 25904-25949  _youtube_api_chat_loop
 22250-22344  _youtube_api_status
 22347-22419  _youtube_channel_status
 25952-26125  _youtube_chat_loop
 24535-24560  _youtube_clip_versuchen
 24864-24877  _youtube_restream_autoconfig
 24880-24904  _youtube_restream_autoconfig_inner
 24974-25002  _youtube_send
 22487-22528  _youtube_set_channel
 24907-24941  _yt_access_token
 24733-24762  _yt_api_get
 25775-25834  _yt_api_nachricht
 25754-25772  _yt_bezahlt
 25840-25901  _yt_chat_lesen
 24944-24962  _yt_live_chat_id
 24970-24971  _yt_sendrate_cfg
 25731-25751  _yt_timeout
  3334-3335   _ytdlp_detect_available
  3350-3352   _ytdlp_einzeln
  3337-3348   _ytdlp_note_result
 13022-13024  _zombie_child_count
  7239-7273   _zuschauer_holen
 27073-27090  _zustand_kennzahlen
  8245-8269   about
  4813-4817   add_ai_log_entry
  5225-5322   add_recording
  4869-4892   add_tracking
  6716-6749   ai
  4380-4479   ai_chat
  4579-4589   ai_history_append
  4591-4596   ai_history_clear
  4568-4577   ai_history_load
  4553-4566   ai_rate_limit_check
  6778-6786   aireset
 19159-19178  azrael_chat
 26130-26233  brain_cmd
  3902-3907   build_recording_cmd
  4895-4898   bulk_add_trackings
  7559-7623   bulkadd
  9748-9864   check_all_trackings
  4946-4958   claim_live_transition
 17957-18718  class KickModerator
 15434-17707  class RestreamManager
  5118-5119   class _AufnahmeLockVerloren
  8733-8794   class _KickClusterSuche
 12241-12283  classify_proxy_anonymity
  6824-7021   cleanup
  5691-5697   cleanup_old_recordings
  5143-5150   clear_recording
 24563-24584  clip_moment
  7710-7786   cookies_cmd
  7789-7832   cookies_datei_cmd
  4860-4866   count_trackings_for_chat
  4800-4811   decide_preferred_recorder
  6216-6363   diag
 26404-26466  einnahmen_cmd
  4761-4777   finish_recording_attempt
  4919-4921   get_all_active_trackings
  5324-5327   get_all_recordings
  4739-4742   get_archive_entry
  2454-2459   get_cookie_health
  5394-5400   get_event_log
  4784-4798   get_last_recording_attempt
  3661-3703   get_live_status
  5405-5408   get_priority_poll_interval
  4779-4782   get_recent_recording_attempts
  5329-5332   get_recording_by_id
  4069-4098   get_redis
  5685-5689   get_storage_stats
  5444-5446   get_tiktok_status_distribution
  4960-4969   get_tracking_state
  4916-4917   get_trackings_for_group
 10560-11028  handle_recording_finished
 26515-26520  hilfe_cmd
  4647-4712   init_db
  5967-6005   live
  9036-9066   live_check_worker
  4153-4200   llm_chat
  4310-4351   llm_chat_sync
  4295-4307   llm_list_models
  5353-5386   log_event
  2071-2104   log_recording_failure
  7982-8039   logs_cmd
 28391-28670  main
  6752-6775   on_ai_media
  8116-8120   on_ai_reply
  8228-8242   on_azrael_mention
  8274-8304   on_callback
 10129-10147  on_chat_migration
  8182-8195   on_link_video
 19184-19289  oracle_handle
  7871-7874   pause_tracking
  5740-5745   profile_keyboard
  5920-5964   quelle
  7933-7979   quota
  9524-9598   reaper_loop
  5440-5442   record_tiktok_status
  6791-6821   recstatus
  4100-4108   redis_get_json
  4111-4117   redis_set_json
 26542-26552  report_cmd
 12286-12288  report_proxy_result
  2742-2784   resolve_tiktok_live_stream
  7877-7880   resume_tracking
 26593-26851  run_bot
 12874-12968  run_flask
  4820-4826   save_tiktok_check
  5122-5141   set_recording_file
  4924-4928   set_tracking_paused
 26500-26512  spenden_cmd
 10153-10164  split_and_send_video
  5830-5872   start
  4745-4759   start_recording_attempt
  7024-7062   stats
  5609-5662   stop_manual_recording
  7883-7930   stoprec
  7626-7647   suche_cmd
  7163-7171   summary_cmd
  8042-8113   sysres
  6365-6509   teststream
  5874-5915   tiktok
  7650-7707   topusers
  6053-6115   track
  6021-6050   track_exact
  6147-6214   tracklist
  5473-5607   trigger_manual_recording
  5048-5083   try_acquire_recording_lock
 26469-26497  unpause_cmd
  6117-6145   untrack
 26288-26401  update_cmd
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
aufnahmechat.py        ass, ausschnitt, beenden, beginnen, clip_beginnt, clip_cmd, clip_fertig, clip_merken, clips_nehmen, clips_offen, concat_liste, einbrennen_cmd, freigeben, geschuetzt, gesprochen, halten, kopf_cmd, kopf_masse, laeuft, mitschnitt, modus, notieren, untertitel_cmd, zusammenschnitt_cmd
aufnahmefolge.py       aufnahme_geglueckt, daten_geflossen, melden_erlaubt, nach_403, nach_frueher_trennung, nach_totem_versuch, sitzung_zuende, sperre_rest, stall_grenze
aufnahmekategorie.py   kategorisiere
aufnahmesitzung.py     abdeckung, angleich_cmd, braucht_angleich, concat_cmd, concat_liste, gehoert_dazu, ist_zieldatei, join_reste, luecken, probe_cmd, sekunden, sitzung_id, teildatei, tonformat, zieldatei
auslieferung.py        schreibe, stand, text
ausschnitt.py          aufraeumen, beginn, cmd, ordner, vergessen, ziel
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
volltext.py            ablegen, bloecke, datum, ensure_schema, entfernen, falten, hervorheben, lage, muster, nachlesen, nachtragen, suchen, telegram_html, uhrzeit, zerlegen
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
