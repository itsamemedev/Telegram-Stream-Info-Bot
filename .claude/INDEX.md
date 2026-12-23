# NIGHTCRAWLER — Navigationskarte

Erzeugt von `python tools/ncpatch.py map`. Nach jeder Änderung an
Routen, Slash-Commands oder Top-Level-Funktionen neu erzeugen.
Zahlen sind Zeilennummern für `ncpatch show` / `ncpatch sym`.

## Flask-Routen in bot.py (34)

```
 11636  GET              /                                                dashboard
 13154  GET              /api/abo/status                                  api_abo_status
 13135  DELETE           /api/annotations/<int:aid>                       api_annotation_delete
 12253  GET              /api/automation/status                           api_automation_status
 12275  POST             /api/automation/toggle                           api_automation_toggle
 22423  GET              /api/channel/categories                          api_channel_categories
 22429  POST             /api/channel/set                                 api_channel_set
 22272  GET              /api/channels/status                             api_channels_status
 21980  GET/DELETE       /api/clip/<fn>                                   api_clip_file
 21963  GET              /api/clips                                       api_clips
 22009  POST/DELETE      /api/clips/clear                                 api_clips_clear
 21909  GET              /api/debug/threads                               api_debug_threads
 13140  GET              /api/events                                      api_events
 12631  GET              /api/events/stream                               api_events_stream
 12490  GET              /api/health                                      api_health
 21940  POST             /api/highlights/config                           api_highlights_config
 11566  POST             /api/login                                       dashboard_login_submit
 13372  GET/POST         /api/notifications/quiet-hours                   api_quiet_hours
 12560  GET              /api/notify/status                               api_notify_status
 12571  POST             /api/notify/test                                 api_notify_test
 13208  GET              /api/proxy/heatmap                               api_proxy_heatmap
 13185  GET              /api/proxy/trend                                 api_proxy_trend
 22027  GET              /api/tts/<fn>                                    api_tts_file
 22853  GET              /api/upload_window                               api_upload_window
 12733  GET              /archive/<int:eid>/download                      archive_download
 12759  GET              /download/<int:recording_id>                     download
 12692  GET              /health                                          health
 21778  GET              /healthz                                         healthz
 11557  GET              /login                                           dashboard_login_page
 11591  GET              /logout                                          dashboard_logout
 11598  GET              /manifest.webmanifest                            pwa_manifest
 22834  GET              /overlay                                         overlay_page
 11622  GET              /pwa-icon-<variant>.png                          pwa_icon
 11608  GET              /sw.js                                           pwa_service_worker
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

## Top-Level-Symbole in bot.py (629 Funktionen, 4 Klassen)

```
 28008-28030  _abbruch_datenbank_unlesbar
  2982-2983   _abo_key
  3003-3021   _abo_probe_dump
 28132-28148  _abschied_wachen
 28151-28169  _abschluss
 17789-17796  _ad_allowlist
 18952-18958  _agent_for
 18961-18977  _ai_telemetry
 19620-19638  _alert
 23279-23329  _alert_monitor_loop
 20357-20414  _alte_beilagen_einsammeln
 23716-23778  _announce_loop
  3934-3944   _anthropic_key
  3947-3949   _anthropic_model
 11064-11067  _arg_int
  2974-2979   _as_dict
 27693-27702  _async_exc_handler
 19841-19863  _audio_tap_cmd
 20926-20985  _audio_tap_melden
 19877-19901  _audio_tap_sammler
 24051-24100  _aufnahme_an_server
 10448-10485  _aufnahme_beim_stopp_sichern
 20299-20320  _aufnahme_chat_ausklang
 20283-20296  _aufnahme_chat_beginnen
 20442-20463  _aufnahme_chat_dienst
 20667-20739  _aufnahme_chat_einarbeiten
 20278-20280  _aufnahme_chat_modus
 20466-20515  _aufnahme_chat_nachtrag
 20323-20354  _aufnahme_chat_vormerken
 20433-20439  _aufnahme_chat_wecken
 26809-26811  _aufnahme_deckel
 20518-20544  _aufnahme_fertigmachen
 23965-24034  _aufnahme_nach_discord
 10488-10506  _aufnahme_platz_frei
 10373-10418  _aufnahme_verteilen
 28096-28116  _aufnahmen_abschliessen
 28033-28093  _aufraeumen
 24989-24998  _auszeit_gescheitert
 11356-11425  _auth_cookie
 11310-11352  _auth_guard
  2202-2207   _auto_on
 21641-21667  _auto_restream_loop
 15065-15098  _avatar_figur_anwenden
 14700-14713  _avatar_figur_melden
 15027-15062  _avatar_figur_tauschen
 14655-14697  _avatar_frames_laden
 14716-14754  _avatar_mund_laden
 14757-14773  _avatar_mundlage
  1317-1334   _avatar_pfade
 14776-14790  _avatar_satz_fehlt
 14793-14853  _avatar_satz_laden
 24972-24975  _azrael_angesprochen
 17839-17852  _azrael_brain_kontext
 25111-25131  _azrael_broadcast_reply
 24923-24954  _azrael_chat_reply
 24895-24920  _azrael_chat_should_reply
 25039-25041  _azrael_gate_cfg
  4480-4496   _azrael_ki
 18980-18994  _azrael_live_state
  4499-4522   _azrael_lokal
 24978-24983  _azrael_nur_lesend
 22720-22734  _azrael_overlay_state
 19036-19044  _azrael_persona_kern
 19499-19556  _azrael_proactive_loop
 24957-24969  _azrael_quote
 18800-18856  _azrael_reaction_to_chats
 25044-25051  _azrael_reply_all_chats
  4525-4540   _azrael_schweigt_melden
 24882-24892  _azrael_self_names
 25079-25108  _azrael_send_to
 14616-14652  _azrael_spricht
 15227-15240  _azrael_stimme_stumm
 19000-19033  _azrael_system
 23411-23414  _backup_active
 23492-23505  _backup_loop
  5745-5768   _betreiber_pruefen
 26898-26902  _betrieb
 27766-27775  _brain_crowdsec_snap
 27934-27937  _brain_db_health
 26094-26134  _brain_fragen
 23200-23209  _brain_growth_loop
 11765-11792  _brain_growth_snapshot
  2893-2927   _brain_hint_delay
 27838-27873  _brain_moderation_snap
  7088-7116   _brain_notify
 27940-27962  _brain_recording_snap
 27778-27835  _brain_restream_health
 27965-27978  _brain_tiktok_status_snap
 12606-12627  _browser_push
 15308-15312  _build_restream_cmd
  5771-5798   _can_stop_tracking
  2313-2335   _capture_set_cookies
 13238-13241  _cfg_get
 13244-13246  _cfg_set
 22380-22419  _channel_set_all
 13681-13684  _chat_connected
 13687-13703  _chat_disconnected
 20427-20430  _chat_einarbeiten_async
 19230-19250  _chat_hype
  9864-9894   _chat_is_forum
 25001-25033  _chat_ki_einstufen
 20247-20272  _chat_listener_abbauen
 19253-19265  _chat_meme_pruefen
 10036-10071  _chat_migriert
 10074-10075  _chat_migriert_async
 13717-13719  _chat_sanitize
 13666-13678  _chat_stat
  4352-4364   _check_ai_models_sync
 11960-12003  _classify_pool_anonymity
   941-963    _claude_chat_sync_metered
 11109-11115  _client_ip
 24525-24539  _clip_chat_ass
 23862-23908  _clip_prune
 23911-23921  _clip_recfile_for
 24436-24513  _clip_schneiden
 24542-24548  _clip_should_velocity
 24103-24189  _clip_to_discord
 20628-20633  _clips_abwarten
  4134-4143   _close_ai_session
 25162-25177  _cohost_broadcast
 25147-25148  _cohost_cfg
 25204-25216  _cohost_fire_highlight
 25151-25159  _cohost_gate
 25180-25201  _cohost_highlight
  7468-7529   _cookie_alarm_loop
  2403-2404   _cookie_autofetch_info
  2387-2391   _cookie_autorefresh_info
 27363-27385  _cookie_bezug_loop
 27388-27413  _cookie_bezug_runde
  2290-2294   _cookie_header
 11118-11123  _cookie_sicher
  2416-2430   _cookies_selbst_holen
  4630-4632   _create_index_safe
  7354-7381   _daily_summary_loop
  3460-3485   _darf_ytdlp_nachschlagen
 12774-12795  _dashboard_adresse
 11138-11142  _dashboard_hostnamen
  1599-1629   _dashboard_trackings_umziehen
 24516-24522  _datei_weg
 23253-23276  _db_maintenance_loop
  7304-7351   _db_vacuum_loop
 12798-12807  _deck_intern_url
 17812-17836  _detect_foreign_ad
  1880-1891   _diag_path_owner
 19320-19365  _director_finalize
 20916-20923  _director_for
 19269-19317  _director_mark
 24341-24344  _disc_state_get
 24347-24362  _disc_state_set
 24037-24048  _discord_aufnahme_gilden
 23181-23190  _discord_bot_starten
 23144-23155  _discord_einladung_merken
 23193-23197  _discord_invite
 23158-23178  _discord_kontext
 24302-24338  _discord_live_thread
 19559-19571  _discord_notify
 23116-23141  _discord_ops_alert
 24200-24298  _discord_post_user
 23781-23787  _discord_stop
  7384-7465   _disk_alarm_loop
 27234-27285  _disk_autoclean
 27549-27562  _disk_guard_loop
 14595-14602  _drossel_hoeher
 14591-14592  _drossel_stufe
 14605-14613  _drossel_zuruecksetzen
 12976-12978  _dump_all_threads
 26905-26919  _einstellungen_startzeile
  2462-2543   _ensure_cookie_file_netscape
  9965-9968   _ensure_notify_topic
 12110-12147  _ensure_proxy_ready
  9904-9927   _ensure_topic
   781-783    _env_int
   786-788    _env_int_range
 19604-19617  _event_webhook
 13464-13477  _evolution_loop
  6494-6528   _extract_file_payload
  1581-1596   _fanout_ziele
 28172-28237  _fatal_vom_botteil
 26814-26829  _fd_grenze_anheben
  5313-5323   _fehler_text
 11055-11061  _feld_falsch_handler
 11859-11877  _fetch_proxy_list
 20216-20244  _fetch_tiktok_room_id
   866-869    _ff_cmd
 20641-20664  _ffprobe_masse
 14519-14535  _fifo_schreiber_wecken
 14307-14312  _find_chromium
  3855-3857   _find_external_recorder
  2606-2608   _find_stream_urls
 13287-13312  _fire_webhooks
  8430-8440   _fork_safe
   974-987    _freeai_chat_sync_metered
  4122-4131   _get_ai_session
  8258-8298   _get_live_info
  3303-3310   _get_resolve_semaphore
  9036-9471   _handle_single_tracking
 27018-27020  _hb
 27023-27040  _hb_while
 21894-21905  _healthz_fuer_aufrufer
 27064-27092  _heap_zurueckgeben
 11429-11446  _herkunft_guard
 13731-13733  _highlight_cfg
 13736-13765  _highlight_observe
 12810-12820  _htmlov_basis_url
 14379-14387  _htmlov_bild_schreiben
 14348-14376  _htmlov_dauerbrowser
 14327-14345  _htmlov_screenshot_cmd
 14315-14324  _htmlov_url
 19903-19913  _httpx_proxy
 13320-13332  _in_quiet_hours
 27993-28005  _init_db_oder_abbruch
 28851-28882  _install_fast_eventloop
 12981-12997  _install_faulthandler
 21687-21696  _intel_ensure_schema
 21739-21774  _intel_index_loop
 21708-21723  _intel_index_one
 21699-21705  _intel_semantic
  5723-5743   _is_authorized
  8797-8818   _is_dead
  2102-2109   _is_process_running
  7118-7125   _is_quiet_hours
  1470-1479   _is_upload_window
  5145-5160   _iso
 11126-11135  _ist_lokal
 11038-11051  _json_error_handler
  5980-5991   _kein_handle_text
  4196-4215   _ki_nach_deckwahl
  4273-4282   _ki_rueckfall_melden
  8672-8679   _kick_cluster_gefunden
  8607-8669   _kick_cluster_weiter
  7167-7209   _kick_follower_count
  7151-7154   _kick_slug
  8577-8604   _kick_ws_pause
 27981-27990  _kickmod_boot
 11495-11512  _koerper_guard
 22615-22626  _kokoro_melden
 22629-22643  _kokoro_sagen
 27329-27332  _lagebild_discord_aufnahme
 27342-27346  _lagebild_kick_chat
 27335-27339  _lagebild_overlay
 27349-27351  _lagebild_spendenziel
 27316-27326  _lagebild_upload
 13349-13351  _latest_popularity
  2036-2045   _laufstand
 27504-27546  _laufstand_loop
 26942-26980  _leistung_erheben
  8147-8174   _link_video_senden
  9023-9034   _live_check_frist_melden
  3037-3050   _live_ohne_stream
 21324-21373  _live_react_loop
 20988-21310  _live_react_worker
  3703-3817   _live_status_aufloesen
 18859-18870  _live_transcript_push
 21312-21322  _live_users
 19426-19496  _living_title_loop
 23417-23489  _local_backup_scan
  5079-5108   _lock_update
 11011-11034  _log_5xx
 26983-27015  _log_schleuse_pruefen
   856-863    _log_sicher
 15320-15332  _looks_like_codec_err
 15315-15317  _looks_like_source_expired
  8516-8525   _loop_erholt
  8482-8513   _loop_fehler
 13000-13009  _loop_heartbeat
 26720-26753  _loop_lag_monitor
 26767-26787  _loop_stockung_melden
 26790-26800  _loop_takt_starten
 13012-13085  _loop_watchdog_thread
 18736-18753  _loyalty_add
 18727-18733  _loyalty_get
 18756-18764  _loyalty_top
  5424-5443   _manual_status
  8820-8821   _mark_dead
 12330-12346  _marketing_loop
 25058-25076  _maybe_handle_command
 27648-27672  _maybe_hype_clip
 23831-23859  _meme_klassifizieren
 20547-20549  _meme_reel_an
 20552-20625  _meme_zusammenschnitt
  4617-4622   _migrate_columns
 25346-25357  _mod_is_exempt
 25360-25365  _mod_warn_first
 25368-25371  _mod_warn_text
 13506-13525  _modlog
 13489-13503  _modlog_schreiben
  1125-1127   _multistream_targets
  3488-3524   _nachschlag_ytdlp
  8443-8444   _nc_create_subprocess_exec
  8447-8448   _nc_create_subprocess_shell
 12444-12461  _news_loop
 13548-13550  _normalize_ingest
  2824-2841   _note_check_duration
  9959-9962   _notify_topic_name
  4218-4223   _nur_free
  4226-4230   _nur_free_sync
  4233-4270   _nur_lokal_sync
  3028-3034   _offline_ergebnis
  3527-3550   _ohne_url_melden
 18885-18893  _oracle_memories
 19180-19214  _oracle_memorize
 18896-18909  _oracle_persona
 18878-18882  _oracle_recent_text
 13954-13955  _ov_atomic_write
 13945-13947  _ov_bar
 17717-17729  _ov_clip_text
 13950-13951  _ov_oneline
 14044-14105  _overlay_kanalweit
 22769-22827  _overlay_push
 14261-14304  _overlay_render_size
 14108-14135  _overlay_sendebild_schreiben
 13617-13621  _overlay_session_reset
 22736-22738  _overlay_src_ok
 13964-13976  _overlay_takt
 17799-17809  _own_invites
 19702-19717  _parakeet_melden
 14256-14258  _parse_size
 15292-15301  _pause_avatar_feeder
  7784-7817   _pause_resume_cmd
  2341-2385   _persist_refreshed_cookies
  2244-2276   _pick_checked_pull_proxy
 11192-11207  _pin_auth_value
 11299-11300  _pin_clear_fail
 11263-11266  _pin_global_gesperrt
 11213-11224  _pin_hmac_schluessel
 11269-11276  _pin_locked
 11279-11296  _pin_note_fail
 11227-11251  _pin_ok
 22517-22542  _piper_pick_model
 22646-22714  _piper_say
 13249-13284  _post_json_threaded
 14235-14253  _probe_video_size
  2130-2147   _proc_is_recorder
 12079-12107  _proxy_pool_refresh_loop
  2210-2241   _proxy_report_recording
  9610-9694   _pruef_runde
  9569-9607   _pruefstand_melden
 26849-26860  _pruefung_verworfen
 12966-12968  _prune_stall_dumps
  2407-2413   _pull_proxy_still
 19575-19601  _push_notify
 11515-11517  _pwa_dir
 11928-11945  _quick_validate_proxy
 13315-13317  _quiet_hours_config
 11458-11491  _rate_guard
  3053-3081   _raumsperre_fragen
 18697-18703  _react_warn
  8345-8384   _reap_proc
 11145-11161  _rebinding_melden
 10303-10370  _rec_auto_abschalten
 10250-10300  _rec_frueh_getrennt
 10115-10195  _rec_kategorie_melden
 10198-10247  _rec_totstreak_fortschreiben
  2864-2886   _record_check_outcome
   851-853    _redact_stream_urls
 12006-12076  _refresh_proxy_pool
  2641-2732   _resolve_via_html
  3084-3280   _resolve_via_webcast_api_v2
  3348-3436   _resolve_via_ytdlp
 24614-24707  _resolve_youtube_ingest
  2617-2638   _resolver_stumm
 13600-13611  _restream_active_sources
 14856-15011  _restream_avatar_feeder_start
 15014-15024  _restream_avatar_feeder_stop
 20742-20880  _restream_chat_guardian
 13768-13853  _restream_chat_push
 13930-13940  _restream_chat_push_async
 14538-14555  _restream_chatbild_start
 27876-27931  _restream_durchreicher
 15274-15289  _restream_fueller_cmd
 14390-14516  _restream_html_overlay_start
 14558-14578  _restream_html_overlay_stop
 21625-21638  _restream_liste_abgleichen
 13559-13582  _restream_overlay_files
 21376-21408  _restream_platform_state
 21584-21619  _restream_resume_after_restart
 13884-13901  _restream_soll_schreiben
 13904-13927  _restream_status_schreiben
 15150-15224  _restream_tts_enqueue_wav
 14181-14229  _restream_tts_feeder
 14178-14179  _restream_tts_fifo_path
 15101-15132  _restream_tts_start
 15134-15148  _restream_tts_stop
 21414-21581  _restream_verify_loop
 23382-23394  _retention_loop
 23376-23379  _retention_scan
  2985-2987   _room_is_abo
  6531-6686   _run_ai_call
 13108-13121  _run_async_from_flask
 28840-28848  _run_selfcheck_and_exit
 23397-23408  _s3_client
  8852-8899   _safe_send
  8923-8982   _safe_send_eins
  5387-5403   _sample_net_throughput
 28820-28837  _sc_bericht
 28761-28817  _sc_dienste
 28668-28758  _sc_ki_und_stimme
 28619-28665  _sc_umgebung
  2930-2960   _schedule_next_check
 23332-23373  _scheduler_loop
  4625-4627   _schema_pk
 13124-13129  _scraper_session
 25374-25413  _screen_full
 12506-12543  _sec_headers
  2601-2603   _select_stream_from_data_section
 28529-28616  _selfcheck
  9971-10005  _send_live_notice
  1493-1497   _should_defer_upload
 23924-23962  _shrink_for_discord
 11520-11553  _sicheres_ziel
 23212-23250  _sicherheits_erinnerung_loop
 27569-27586  _sign_health_check
 27589-27608  _sign_health_loop
  5163-5193   _sitzung_bestimmen
 21874-21887  _sparen_lage
  8460-8471   _spawn
 29273-29303  _spawn_from_flask
 26863-26869  _speicher_maps
 26872-26887  _speicher_pflegen
 19915-20213  _start_chat_listener
 26832-26846  _start_gesperrt
 13088-13105  _start_loop_watchdog
 12392-12441  _stats_loop
 12371-12374  _stats_output_path
 12377-12389  _stats_write
 22602-22612  _stimme_laenge
 22554-22568  _stimme_saubern
 22575-22599  _stimme_schon_gesagt
  9550-9566   _storage_cleanup_loop
 27628-27635  _story_for
  3879-3885   _stream_url_expiry
  3887-3892   _stream_url_ttl
 17762-17769  _streamer_persona_get
 23514-23674  _system_backup
 23683-23713  _system_backup_loop
 12926-12944  _task_auf_bot_schleife
 26372-26388  _telegram_befehlsmenue
  8528-8574   _telegram_polling_fehler
 26404-26439  _telegram_starten
  1551-1578   _telegram_ziele
 11880-11919  _test_proxy
 12302-12318  _testpush_resolve_live
 20636-20638  _text_schreiben
  8909-8920   _tg_abgelehnt_melden
  8114-8122   _tg_botname
  8902-8906   _tg_html_modus
  8072-8111   _tg_ki_dialog
 10023-10033  _tg_migriert_laden
 10019-10020  _tg_migriert_pfad
  8823-8844   _tg_sprache_setzen
  9833-9843   _tg_topics_load_into_mem
  9830-9831   _tg_topics_path
  9845-9852   _tg_topics_save
 19371-19399  _titel_setzen
 19402-19423  _titel_verteilen
 11164-11174  _token_ok
  9930-9946   _topic_anlegen
  9855-9862   _topic_forget
 13335-13346  _tracking_max_duration
  4893-4907   _tracking_remove_cleanup
  4924-4936   _tracking_resume_cleanup
  1938-1961   _try_attach_file_handler
 22544-22552  _tts_cleanup
 27288-27308  _tunnel_lage
 27449-27501  _tunnel_wacht_loop
 22045-22096  _twitch_channel_status
 25416-25577  _twitch_chat_loop
 24368-24381  _twitch_clip_versuchen
 25227-25333  _twitch_eventsub_loop
  1682-1702   _upload_queue_abarbeiten
  1529-1549   _upload_queue_add
  1647-1655   _upload_queue_count
  1705-1749   _upload_queue_eintrag
  1499-1503   _upload_queue_load
  1752-1785   _upload_queue_nachher
  1489-1491   _upload_queue_path
  1632-1636   _upload_queue_remove
  1523-1527   _upload_queue_save
  1506-1521   _upload_queue_schreibbar
  1639-1645   _upload_queue_update
 10421-10445  _upload_rest_sichern
  1657-1679   _upload_window_loop
  8318-8325   _uptime_s
 13536-13545  _url_host
  3553-3651   _url_nachschlag
   934-938    _usage_record_claude
 27741-27763  _v37_pause_source
 27705-27715  _v37_restream_restart
 27718-27738  _v37_unpause_source
  8746-8790   _verbindung_verloren
  7249-7293   _viewer_sample_loop
 11303-11306  _wants_html
  8328-8342   _warn_empty_env
 27095-27220  _watchdog_loop
 24854-24862  _wchat_thank_ok
 27416-27446  _werkzeug_wacht_loop
 19643-19681  _whisper_get_model
  8419-8427   _whisper_native_section
 18684-18690  _whisper_pool
 19807-19839  _whisper_segments
 19683-19699  _whisper_stumm
 19720-19804  _whisper_transcribe
 14017-14041  _write_restream_overlay
 13979-14014  _write_restream_overlay_async
 25753-25798  _youtube_api_chat_loop
 22099-22193  _youtube_api_status
 22196-22268  _youtube_channel_status
 25801-25974  _youtube_chat_loop
 24384-24409  _youtube_clip_versuchen
 24713-24726  _youtube_restream_autoconfig
 24729-24753  _youtube_restream_autoconfig_inner
 24823-24851  _youtube_send
 22336-22377  _youtube_set_channel
 24756-24790  _yt_access_token
 24582-24611  _yt_api_get
 25624-25683  _yt_api_nachricht
 25603-25621  _yt_bezahlt
 25689-25750  _yt_chat_lesen
 24793-24811  _yt_live_chat_id
 24819-24820  _yt_sendrate_cfg
 25580-25600  _yt_timeout
  3327-3328   _ytdlp_detect_available
  3343-3345   _ytdlp_einzeln
  3330-3341   _ytdlp_note_result
 12971-12973  _zombie_child_count
  7212-7246   _zuschauer_holen
 26922-26939  _zustand_kennzahlen
  8194-8218   about
  4806-4810   add_ai_log_entry
  5201-5295   add_recording
  4862-4885   add_tracking
  6689-6722   ai
  4373-4472   ai_chat
  4572-4582   ai_history_append
  4584-4589   ai_history_clear
  4561-4570   ai_history_load
  4546-4559   ai_rate_limit_check
  6751-6759   aireset
 19047-19066  azrael_chat
 25979-26082  brain_cmd
  3895-3900   build_recording_cmd
  4888-4891   bulk_add_trackings
  7532-7596   bulkadd
  9697-9813   check_all_trackings
  4939-4951   claim_live_transition
 17855-18616  class KickModerator
 15335-17605  class RestreamManager
  5111-5112   class _AufnahmeLockVerloren
  8682-8743   class _KickClusterSuche
 12190-12232  classify_proxy_anonymity
  6797-6994   cleanup
  5664-5670   cleanup_old_recordings
  5136-5143   clear_recording
 24412-24433  clip_moment
  7659-7735   cookies_cmd
  7738-7781   cookies_datei_cmd
  4853-4859   count_trackings_for_chat
  4793-4804   decide_preferred_recorder
  6189-6336   diag
 26253-26315  einnahmen_cmd
  4754-4770   finish_recording_attempt
  4912-4914   get_all_active_trackings
  5297-5300   get_all_recordings
  4732-4735   get_archive_entry
  2447-2452   get_cookie_health
  5367-5373   get_event_log
  4777-4791   get_last_recording_attempt
  3654-3696   get_live_status
  5378-5381   get_priority_poll_interval
  4772-4775   get_recent_recording_attempts
  5302-5305   get_recording_by_id
  4062-4091   get_redis
  5658-5662   get_storage_stats
  5417-5419   get_tiktok_status_distribution
  4953-4962   get_tracking_state
  4909-4910   get_trackings_for_group
 10509-10977  handle_recording_finished
 26364-26369  hilfe_cmd
  4640-4705   init_db
  5940-5978   live
  8985-9015   live_check_worker
  4146-4193   llm_chat
  4303-4344   llm_chat_sync
  4288-4300   llm_list_models
  5326-5359   log_event
  2064-2097   log_recording_failure
  7931-7988   logs_cmd
 28240-28519  main
  6725-6748   on_ai_media
  8065-8069   on_ai_reply
  8177-8191   on_azrael_mention
  8223-8253   on_callback
 10078-10096  on_chat_migration
  8131-8144   on_link_video
 19072-19177  oracle_handle
  7820-7823   pause_tracking
  5713-5718   profile_keyboard
  5893-5937   quelle
  7882-7928   quota
  9473-9547   reaper_loop
  5413-5415   record_tiktok_status
  6764-6794   recstatus
  4093-4101   redis_get_json
  4104-4110   redis_set_json
 26391-26401  report_cmd
 12235-12237  report_proxy_result
  2735-2777   resolve_tiktok_live_stream
  7826-7829   resume_tracking
 26442-26700  run_bot
 12823-12917  run_flask
  4813-4819   save_tiktok_check
  5115-5134   set_recording_file
  4917-4921   set_tracking_paused
 26349-26361  spenden_cmd
 10102-10113  split_and_send_video
  5803-5845   start
  4738-4752   start_recording_attempt
  6997-7035   stats
  5582-5635   stop_manual_recording
  7832-7879   stoprec
  7136-7144   summary_cmd
  7991-8062   sysres
  6338-6482   teststream
  5847-5888   tiktok
  7599-7656   topusers
  6026-6088   track
  5994-6023   track_exact
  6120-6187   tracklist
  5446-5580   trigger_manual_recording
  5041-5076   try_acquire_recording_lock
 26318-26346  unpause_cmd
  6090-6118   untrack
 26137-26250  update_cmd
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
ffmpeg_filters.py      anzeige_groesse, avatar_kette, chat_kasten, chat_umbruch_w, chat_zeilen, drawtext_chain, studio_chain, studio_masse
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
overlaybrowser.py      browser_cmd, class Dauerbrowser, class OverlayBrowserFehler, class SeiteNichtErreichbar, fifo_schreiben, gruppe_befund, lage, png_vollstaendig, teilen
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
