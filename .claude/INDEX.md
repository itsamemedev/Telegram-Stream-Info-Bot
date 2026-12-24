# NIGHTCRAWLER — Navigationskarte

Erzeugt von `python tools/ncpatch.py map`. Nach jeder Änderung an
Routen, Slash-Commands oder Top-Level-Funktionen neu erzeugen.
Zahlen sind Zeilennummern für `ncpatch show` / `ncpatch sym`.

## Flask-Routen in bot.py (34)

```
 11889  GET              /                                                dashboard
 13407  GET              /api/abo/status                                  api_abo_status
 13388  DELETE           /api/annotations/<int:aid>                       api_annotation_delete
 12506  GET              /api/automation/status                           api_automation_status
 12528  POST             /api/automation/toggle                           api_automation_toggle
 22796  GET              /api/channel/categories                          api_channel_categories
 22802  POST             /api/channel/set                                 api_channel_set
 22645  GET              /api/channels/status                             api_channels_status
 22353  GET/DELETE       /api/clip/<fn>                                   api_clip_file
 22336  GET              /api/clips                                       api_clips
 22382  POST/DELETE      /api/clips/clear                                 api_clips_clear
 22282  GET              /api/debug/threads                               api_debug_threads
 13393  GET              /api/events                                      api_events
 12884  GET              /api/events/stream                               api_events_stream
 12743  GET              /api/health                                      api_health
 22313  POST             /api/highlights/config                           api_highlights_config
 11819  POST             /api/login                                       dashboard_login_submit
 13625  GET/POST         /api/notifications/quiet-hours                   api_quiet_hours
 12813  GET              /api/notify/status                               api_notify_status
 12824  POST             /api/notify/test                                 api_notify_test
 13461  GET              /api/proxy/heatmap                               api_proxy_heatmap
 13438  GET              /api/proxy/trend                                 api_proxy_trend
 22400  GET              /api/tts/<fn>                                    api_tts_file
 23226  GET              /api/upload_window                               api_upload_window
 12986  GET              /archive/<int:eid>/download                      archive_download
 13012  GET              /download/<int:recording_id>                     download
 12945  GET              /health                                          health
 22151  GET              /healthz                                         healthz
 11810  GET              /login                                           dashboard_login_page
 11844  GET              /logout                                          dashboard_logout
 11851  GET              /manifest.webmanifest                            pwa_manifest
 23207  GET              /overlay                                         overlay_page
 11875  GET              /pwa-icon-<variant>.png                          pwa_icon
 11861  GET              /sw.js                                           pwa_service_worker
```

## Flask-Routen in Blueprints, nc/routes/ (369)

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
   222  GET/POST         /api/azrael/context                              api_azrael_context   [nc/routes/azrael.py]
   121  GET              /api/azrael/core                                 api_azrael_core   [nc/routes/azrael.py]
   343  POST             /api/azrael/live_pause                           api_azrael_live_pause   [nc/routes/azrael.py]
   329  GET              /api/azrael/live_status                          api_azrael_live_status   [nc/routes/azrael.py]
   351  POST             /api/azrael/live_test                            api_azrael_live_test   [nc/routes/azrael.py]
   175  GET              /api/azrael/memories                             api_azrael_memories   [nc/routes/azrael.py]
   419  POST             /api/azrael/persona                              api_azrael_persona_set   [nc/routes/azrael.py]
   410  GET              /api/azrael/personas                             api_azrael_personas   [nc/routes/azrael.py]
   315  GET              /api/azrael/piper_status                         api_azrael_piper_status   [nc/routes/azrael.py]
   191  POST             /api/azrael/react                                api_azrael_react   [nc/routes/azrael.py]
   231  GET              /api/azrael/reaction                             api_azrael_reaction   [nc/routes/azrael.py]
   243  GET              /api/azrael/reactions                            api_azrael_reactions   [nc/routes/azrael.py]
   374  GET              /api/azrael/transcript                           api_azrael_transcript   [nc/routes/azrael.py]
   281  POST             /api/azrael/tts_test                             api_azrael_tts_test   [nc/routes/azrael.py]
   267  GET              /api/azrael/voices                               api_azrael_voices   [nc/routes/azrael.py]
   381  GET/POST         /api/azrael/whisper_model                        api_azrael_whisper_model   [nc/routes/azrael.py]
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
    96  POST             /api/chat/send                                   api_chat_send   [nc/routes/chat.py]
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
   124  POST             /api/kickmod/config                              api_kickmod_config   [nc/routes/kickmod.py]
   151  POST             /api/kickmod/import_badwords                     api_kickmod_import_badwords   [nc/routes/kickmod.py]
   172  GET              /api/kickmod/learned                             api_kickmod_learned   [nc/routes/kickmod.py]
   203  POST             /api/kickmod/learned/clear                       api_kickmod_learned_clear   [nc/routes/kickmod.py]
   179  POST             /api/kickmod/learned/promote                     api_kickmod_learned_promote   [nc/routes/kickmod.py]
   243  POST             /api/kickmod/say                                 api_kickmod_say   [nc/routes/kickmod.py]
   209  POST             /api/kickmod/start                               api_kickmod_start   [nc/routes/kickmod.py]
    86  GET              /api/kickmod/status                              api_kickmod_status   [nc/routes/kickmod.py]
   227  POST             /api/kickmod/stop                                api_kickmod_stop   [nc/routes/kickmod.py]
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
   262  GET              /api/ops/audit                                   api_ops_audit   [nc/routes/ops.py]
   329  GET              /api/ops/db-stats                                api_ops_db_stats   [nc/routes/ops.py]
   352  GET              /api/ops/disk-breakdown                          api_ops_disk_breakdown   [nc/routes/ops.py]
   208  GET              /api/ops/errors                                  api_ops_errors   [nc/routes/ops.py]
   275  GET              /api/ops/healthcheck                             api_ops_healthcheck   [nc/routes/ops.py]
   524  GET              /api/ops/log-tail                                api_ops_log_tail   [nc/routes/ops.py]
    85  GET              /api/ops/logtail                                 api_ops_logtail   [nc/routes/ops.py]
   173  GET              /api/ops/metrics                                 api_ops_metrics   [nc/routes/ops.py]
   156  GET              /api/ops/resource_history                        api_ops_resource_history   [nc/routes/ops.py]
   390  GET              /api/ops/version                                 api_ops_version   [nc/routes/ops.py]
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
    88  GET              /api/recordings/<int:rid>/ausschnitt             api_recording_ausschnitt   [nc/routes/suche.py]
   648  POST             /api/recordings/<int:rid>/bookmark               api_recording_bookmark   [nc/routes/recordings.py]
   112  POST             /api/recordings/<int:rid>/clip                   api_recording_clip   [nc/routes/suche.py]
   133  GET              /api/recordings/<int:rid>/clip                   api_recording_clip_lage   [nc/routes/suche.py]
   696  POST             /api/recordings/<int:rid>/fingerprint            api_recording_fingerprint   [nc/routes/recordings.py]
   577  GET              /api/recordings/<int:rid>/inspect                api_recording_inspect   [nc/routes/recordings.py]
   913  POST             /api/recordings/<int:rid>/label                  api_recording_label   [nc/routes/recordings.py]
   670  GET              /api/recordings/<int:rid>/manifest               api_recording_manifest   [nc/routes/recordings.py]
   631  GET/POST/DELETE  /api/recordings/<int:rid>/notes                  api_recording_notes   [nc/routes/recordings.py]
   604  GET              /api/recordings/<int:rid>/quality                api_recording_quality   [nc/routes/recordings.py]
   887  POST             /api/recordings/<int:rid>/rating                 api_recording_rating   [nc/routes/recordings.py]
   750  POST             /api/recordings/<int:rid>/restore                api_recording_restore   [nc/routes/recordings.py]
   846  POST             /api/recordings/<int:rid>/star                   api_recording_star   [nc/routes/recordings.py]
    69  GET              /api/recordings/<int:rid>/text                   api_recording_text   [nc/routes/suche.py]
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
   529  POST             /api/restream/<int:rid>/delete                   api_restream_delete   [nc/routes/restream.py]
   507  POST             /api/restream/<int:rid>/edit                     api_restream_edit   [nc/routes/restream.py]
   573  POST             /api/restream/<int:rid>/start                    api_restream_start   [nc/routes/restream.py]
   596  POST             /api/restream/<int:rid>/stop                     api_restream_stop   [nc/routes/restream.py]
   648  GET              /api/restream/chatfeed                           api_restream_chatfeed   [nc/routes/restream.py]
   476  POST             /api/restream/create                             api_restream_create   [nc/routes/restream.py]
   291  GET              /api/restream/deck                               api_restream_deck   [nc/routes/restream.py]
   786  GET              /api/restream/figur                              api_restream_figur   [nc/routes/restream.py]
   792  POST             /api/restream/figur                              api_restream_figur_setzen   [nc/routes/restream.py]
   172  GET              /api/restream/health                             api_restream_health   [nc/routes/restream.py]
   670  POST             /api/restream/layout                             api_restream_layout   [nc/routes/restream.py]
   439  GET              /api/restream/list                               api_restream_list   [nc/routes/restream.py]
   716  GET              /api/restream/pausenbild                         api_restream_pausenbild   [nc/routes/restream.py]
   736  POST             /api/restream/pausenbild                         api_restream_pausenbild_hochladen   [nc/routes/restream.py]
   762  DELETE           /api/restream/pausenbild                         api_restream_pausenbild_zuruecksetzen   [nc/routes/restream.py]
   723  GET              /api/restream/pausenbild/bild                    api_restream_pausenbild_bild   [nc/routes/restream.py]
   140  POST             /api/restream/report                             api_restream_report   [nc/routes/restream.py]
   609  POST             /api/restream/start_all                          api_restream_start_all   [nc/routes/restream.py]
   635  POST             /api/restream/stop_all                           api_restream_stop_all   [nc/routes/restream.py]
   216  GET              /api/restream/testpush                           api_testpush_status   [nc/routes/restream.py]
   241  POST             /api/restream/testpush                           api_testpush_run   [nc/routes/restream.py]
   414  GET              /api/restream/verify                             api_restream_verify   [nc/routes/restream.py]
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
    44  GET              /api/suche                                       api_suche   [nc/routes/suche.py]
   219  GET              /api/summary/preview                             api_summary_preview   [nc/routes/auskunft.py]
    75  GET              /api/system                                      api_system   [nc/routes/systemlage.py]
   117  GET              /api/system-resources                            api_system_resources   [nc/routes/health.py]
   179  GET              /api/system/check_timing                         api_check_timing   [nc/routes/systemlage.py]
   119  GET              /api/system/config_drift                         api_config_drift   [nc/routes/systemlage.py]
   142  GET              /api/system/config_snapshot                      api_system_config_snapshot   [nc/routes/systemlage.py]
   244  GET              /api/system/preflight                            api_system_preflight   [nc/routes/systemlage.py]
   106  GET              /api/system/preflight_history                    api_system_preflight_history   [nc/routes/systemlage.py]
   381  GET              /api/system/resilience                           api_system_resilience   [nc/routes/systemlage.py]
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
   126  POST             /api/tunnel/set                                  api_tunnel_set   [nc/routes/ops.py]
   105  GET              /api/tunnel/status                               api_tunnel_status   [nc/routes/ops.py]
   137  POST             /api/tunnel/test                                 api_tunnel_test   [nc/routes/ops.py]
   118  POST             /api/tunnel/toggle                               api_tunnel_toggle   [nc/routes/ops.py]
   125  GET              /api/twitch/oauth/callback                       api_twitch_oauth_callback   [nc/routes/twitch.py]
    77  POST             /api/twitch/oauth/redirect                       api_twitch_oauth_redirect   [nc/routes/twitch.py]
   101  GET              /api/twitch/oauth/start                          api_twitch_oauth_start   [nc/routes/twitch.py]
    55  GET              /api/twitch/oauth/status                         api_twitch_oauth_status   [nc/routes/twitch.py]
   457  GET              /api/update/backups                              api_update_backups   [nc/routes/ops.py]
   418  GET              /api/update/check                                api_update_check   [nc/routes/ops.py]
   480  GET              /api/update/restart                              api_update_restart_lage   [nc/routes/ops.py]
   494  POST             /api/update/restart                              api_update_restart   [nc/routes/ops.py]
   462  POST             /api/update/rollback                             api_update_rollback   [nc/routes/ops.py]
   444  POST             /api/update/start                                api_update_start   [nc/routes/ops.py]
   437  GET              /api/update/status                               api_update_status   [nc/routes/ops.py]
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
  2927  /about                  Ueber diesen Bot
  1322  /ai                     
  2927  /aireset                KI-Kontext zuruecksetzen
  1820  /ask                    
  1455  /assign_role            
  1522  /ban                    
  2885  /botstats               
  2927  /brain                  Brain-Lage: Regeln, Agenten, Empfehlungen
  2927  /bulkadd                Mehrere User auf einmal tracken · a b c
  2927  /cleanup                Alte Aufnahmen aufraeumen
  2181  /clearwarns             
  2843  /clip                   
  2828  /clipoftheweek          
  1968  /clips                  
  2927  /cookies                Cookie-Status — mit 'holen' selbst beziehen · [holen]
  1396  /create_category        
  1349  /create_channel         
  1440  /create_group           
  1411  /create_role            
  1373  /create_voice           
  1694  /daily                  
  2927  /diag                   Vollstaendige Diagnose
  2927  /einnahmen              Einnahmen und Spenden
  1858  /event                  
  1899  /events                 
  2037  /follow                 
  2017  /help                   
  1505  /kick                   
  1666  /leaderboard            
  2927  /live                   Live-Status sofort pruefen · @user
  1955  /livenow                
  2927  /logs                   Letzte Fehler aus dem Log
  2927  /pause                  Tracking pausieren · @user
  1991  /post_test              
  1778  /profile                
  1557  /purge                  
  2927  /quelle                 Stream-Quellen eines Live-Nutzers messen (alle Wege, ffprobe
  2927  /quota                  Speicher-Quota
  1653  /rank                   
  1943  /recstatus              
  1469  /remove_role            
  2927  /report                 Azrael-Sentinel-Wochenreport
  1335  /restream_status        
  2927  /resume                 Tracking fortsetzen · @user
  1483  /set_channel_perms      
  1617  /setup_community        
  1634  /setup_targets          
  1929  /spenden                
  2078  /stats                  
  1294  /status                 
  2927  /stoprec                Laufende Aufnahme sauber beenden · @user
  2212  /streaminfo             
  2927  /suche                  In allen Aufnahmen suchen: Gesagtes, Chat, Notizen · ‹worte›
  2927  /summary                Tageszusammenfassung
  2927  /sysres                 System-Ressourcen
  2927  /teststream             Recorder-Selbsttest · @user
  2927  /tiktok                 Profil-Analyse eines TikTok-Accounts · ‹name›
  1536  /timeout                
  2103  /topstreamers           
  2927  /topusers               Top-Streamer nach Aufnahmen
  1194  /track                  
  2927  /track_exact            Exakten Usernamen tracken (ohne Korrektur) · ‹name›
  1307  /tracklist              
  2053  /unfollow               
  2927  /unpause                Auto-pausierte Quelle wieder aktivieren · @user
  1247  /untrack                
  2126  /warn                   
  2161  /warnings               
```

## Discord-Events in discordbot.py (4)

```
  3031  on_member_join
  2988  on_message
  2948  on_raw_reaction_add
  3068  on_ready
```

## Top-Level-Symbole in telegramversand.py (10 Funktionen)

```
   475-479    _fehler_meldung
   576-604    _nachteilen
   607-637    _neu_kodiert
   482-545    _teile_bereiten
   427-452    _teile_freigeben
   412-424    _teile_holen
   548-573    _teilen_oder_reparieren
    59-74     konfiguriere
    77-395    split_and_send_video
   455-472    teil_pause_s
```

## Top-Level-Symbole in discordbot.py (75 Funktionen)

```
  2324-2375   _award_xp
  1571-1587   _bereiche_bericht
   568-579    _clip_kopieren
  2540-2569   _clip_week_leader
  2593-2604   _clipoftheweek_loop
   679-732    _clips_einsortieren
  3187-3251   _community_events_loop
   370-379    _dc_abbruch_melden
  2294-2300   _dc_bereit
  2251-2273   _dc_client
   353-367    _dc_fehlerart
  2276-2285   _dc_offen
  2303-2315   _dc_warten
  3290-3316   _disc_automod_check
   486-491    _disc_sprache_setzen
  2378-2426   _discord_ai_automod
   904-946    _discord_automod
  2429-2449   _discord_azrael_reply
  2744-3144   _discord_run_once
   260-337    _discord_start
  1036-1048   _eingabe_satz
   382-436    _ensure_discord_invite
  3150-3184   _ensure_error_channel
   515-528    _ensure_rank_roles
  1157-1171   _ensure_team_roles
  3254-3284   _error_channel_loop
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

## Top-Level-Symbole in bot.py (670 Funktionen, 4 Klassen)

```
 28246-28268  _abbruch_datenbank_unlesbar
  3066-3067   _abo_key
  3087-3105   _abo_probe_dump
 28508-28524  _abschied_wachen
 28527-28545  _abschluss
 28389-28426  _absturz_reste_sichern
 18252-18261  _ad_allowlist
 19255-19261  _agent_for
 19264-19280  _ai_telemetry
 19923-19941  _alert
 23652-23702  _alert_monitor_loop
 20668-20725  _alte_beilagen_einsammeln
 24089-24151  _announce_loop
  4018-4028   _anthropic_key
  4031-4033   _anthropic_model
 11317-11320  _arg_int
  3058-3063   _as_dict
 27911-27920  _async_exc_handler
 20146-20168  _audio_tap_cmd
 21237-21296  _audio_tap_melden
 20182-20206  _audio_tap_sammler
 24424-24473  _aufnahme_an_server
 10669-10711  _aufnahme_beim_stopp_sichern
 20610-20631  _aufnahme_chat_ausklang
 20591-20607  _aufnahme_chat_beginnen
 20753-20774  _aufnahme_chat_dienst
 20978-21050  _aufnahme_chat_einarbeiten
 20586-20588  _aufnahme_chat_modus
 20777-20826  _aufnahme_chat_nachtrag
 20634-20665  _aufnahme_chat_vormerken
 20744-20750  _aufnahme_chat_wecken
 27023-27025  _aufnahme_deckel
 20829-20855  _aufnahme_fertigmachen
 24338-24407  _aufnahme_nach_discord
  1765-1786   _aufnahme_nachbereiten
 10714-10732  _aufnahme_platz_frei
 10574-10628  _aufnahme_verteilen
 28355-28386  _aufnahmen_abschliessen
 28271-28334  _aufraeumen
 11609-11678  _auth_cookie
 11563-11605  _auth_guard
  2286-2291   _auto_on
 21982-22008  _auto_restream_loop
 15366-15399  _avatar_figur_anwenden
 14965-14978  _avatar_figur_melden
 15328-15363  _avatar_figur_tauschen
 14920-14962  _avatar_frames_laden
 14981-15019  _avatar_mund_laden
 15022-15038  _avatar_mundlage
  1334-1351   _avatar_pfade
 15041-15055  _avatar_satz_fehlt
 15133-15146  _avatar_satz_holen
 15123-15130  _avatar_satz_kennung
 15058-15120  _avatar_satz_laden
 25349-25352  _azrael_angesprochen
 18287-18300  _azrael_brain_kontext
 25515-25535  _azrael_broadcast_reply
 25300-25331  _azrael_chat_reply
 25272-25297  _azrael_chat_should_reply
 25430-25432  _azrael_gate_cfg
  4574-4590   _azrael_ki
 19283-19297  _azrael_live_state
  4593-4616   _azrael_lokal
 23093-23107  _azrael_overlay_state
 19339-19347  _azrael_persona_kern
 19802-19859  _azrael_proactive_loop
 25334-25346  _azrael_quote
 19110-19149  _azrael_reaction_to_chats
 25435-25442  _azrael_reply_all_chats
  4619-4634   _azrael_schweigt_melden
 25259-25269  _azrael_self_names
 25511-25512  _azrael_send_to
 14881-14917  _azrael_spricht
 15528-15541  _azrael_stimme_stumm
 19303-19336  _azrael_system
 23784-23787  _backup_active
 23865-23878  _backup_loop
  5865-5888   _betreiber_pruefen
 27116-27120  _betrieb
 27984-27993  _brain_crowdsec_snap
 28152-28155  _brain_db_health
 26315-26355  _brain_fragen
 23573-23582  _brain_growth_loop
 12018-12045  _brain_growth_snapshot
  2977-3011   _brain_hint_delay
 28056-28091  _brain_moderation_snap
  7103-7131   _brain_notify
 28158-28180  _brain_recording_snap
 27996-28053  _brain_restream_health
 28183-28196  _brain_tiktok_status_snap
 12859-12880  _browser_push
 14509-14518  _bruecke_leinwand
 15609-15613  _build_restream_cmd
  5891-5918   _can_stop_tracking
  2397-2419   _capture_set_cookies
 13491-13494  _cfg_get
 13497-13499  _cfg_set
 22753-22792  _channel_set_all
 25372-25375  _chat_antworten
 25355-25369  _chat_azrael
 13934-13937  _chat_connected
 13940-13956  _chat_disconnected
 20738-20741  _chat_einarbeiten_async
 19533-19553  _chat_hype
 10024-10054  _chat_is_forum
 25394-25424  _chat_ki_einstufen
 20552-20580  _chat_listener_abbauen
 19556-19568  _chat_meme_pruefen
 10237-10272  _chat_migriert
 10275-10276  _chat_migriert_async
 13970-13972  _chat_sanitize
 25470-25502  _chat_senden
 25505-25508  _chat_senden_ok
 13919-13931  _chat_stat
  4446-4458   _check_ai_models_sync
 12213-12256  _classify_pool_anonymity
   952-974    _claude_chat_sync_metered
 11362-11368  _client_ip
 24898-24912  _clip_chat_ass
 24235-24281  _clip_prune
 24284-24294  _clip_recfile_for
 24809-24886  _clip_schneiden
 24915-24921  _clip_should_velocity
 24476-24562  _clip_to_discord
 20939-20944  _clips_abwarten
  4228-4237   _close_ai_session
 25566-25575  _cohost_broadcast
 25551-25552  _cohost_cfg
 25603-25615  _cohost_fire_highlight
 25555-25563  _cohost_gate
 25578-25600  _cohost_highlight
  7512-7573   _cookie_alarm_loop
  2487-2488   _cookie_autofetch_info
  2471-2475   _cookie_autorefresh_info
 27581-27603  _cookie_bezug_loop
 27606-27631  _cookie_bezug_runde
  2374-2378   _cookie_header
 11371-11376  _cookie_sicher
  2500-2514   _cookies_selbst_holen
  4724-4726   _create_index_safe
  7398-7425   _daily_summary_loop
  3544-3569   _darf_ytdlp_nachschlagen
 13027-13048  _dashboard_adresse
 11391-11395  _dashboard_hostnamen
  1657-1687   _dashboard_trackings_umziehen
 24889-24895  _datei_weg
 23626-23649  _db_maintenance_loop
  7319-7366   _db_vacuum_loop
 13051-13060  _deck_intern_url
  1964-1975   _diag_path_owner
 19623-19668  _director_finalize
 21227-21234  _director_for
 19572-19620  _director_mark
 24714-24717  _disc_state_get
 24720-24735  _disc_state_set
 24410-24421  _discord_aufnahme_gilden
 23554-23563  _discord_bot_starten
 23517-23528  _discord_einladung_merken
 23566-23570  _discord_invite
 23531-23551  _discord_kontext
 24675-24711  _discord_live_thread
 19862-19874  _discord_notify
 23489-23514  _discord_ops_alert
 24573-24671  _discord_post_user
 24154-24160  _discord_stop
  7428-7509   _disk_alarm_loop
 27452-27503  _disk_autoclean
 27767-27780  _disk_guard_loop
 14860-14867  _drossel_hoeher
 14856-14857  _drossel_stufe
 14870-14878  _drossel_zuruecksetzen
 13229-13231  _dump_all_threads
 27123-27137  _einstellungen_startzeile
  2546-2627   _ensure_cookie_file_netscape
 10125-10128  _ensure_notify_topic
 12363-12400  _ensure_proxy_ready
 10064-10087  _ensure_topic
   790-792    _env_int
   795-797    _env_int_range
 19907-19920  _event_webhook
 13717-13730  _evolution_loop
  6614-6648   _extract_file_payload
  1639-1654   _fanout_ziele
 28548-28613  _fatal_vom_botteil
 27028-27043  _fd_grenze_anheben
  5429-5439   _fehler_text
 11308-11314  _feld_falsch_handler
 12112-12130  _fetch_proxy_list
 20521-20549  _fetch_tiktok_room_id
   877-880    _ff_cmd
 20952-20975  _ffprobe_masse
 14784-14800  _fifo_schreiber_wecken
 14572-14577  _find_chromium
  3939-3941   _find_external_recorder
  2690-2692   _find_stream_urls
 13540-13565  _fire_webhooks
  8547-8557   _fork_safe
   985-998    _freeai_chat_sync_metered
  7706-7711   _fundclip_in_den_chat
  7686-7703   _fundclip_knopf
  7676-7683   _fundclip_senden
 19166-19173  _gesprochen_notieren
  4216-4225   _get_ai_session
  8375-8415   _get_live_info
  3387-3394   _get_resolve_semaphore
  9211-9629   _handle_single_tracking
 27236-27238  _hb
 27241-27258  _hb_while
 22267-22278  _healthz_fuer_aufrufer
 27282-27310  _heap_zurueckgeben
 11682-11699  _herkunft_guard
 13984-13986  _highlight_cfg
 13989-14018  _highlight_observe
 13063-13073  _htmlov_basis_url
 14644-14652  _htmlov_bild_schreiben
 14613-14641  _htmlov_dauerbrowser
 14592-14610  _htmlov_screenshot_cmd
 14580-14589  _htmlov_url
 20208-20218  _httpx_proxy
 13573-13585  _in_quiet_hours
 28211-28224  _init_db_oder_abbruch
 29215-29246  _install_fast_eventloop
 13234-13250  _install_faulthandler
 22028-22037  _intel_ensure_schema
 22116-22147  _intel_index_loop
 22049-22066  _intel_index_one
 22082-22113  _intel_index_runde
 22040-22046  _intel_semantic
  5843-5863   _is_authorized
  8914-8935   _is_dead
  2186-2193   _is_process_running
  7133-7140   _is_quiet_hours
  1487-1496   _is_upload_window
  5241-5256   _iso
 11379-11388  _ist_lokal
 25449-25450  _ist_orakel_befehl
 11291-11304  _json_error_handler
  6100-6111   _kein_handle_text
  4290-4309   _ki_nach_deckwahl
  4367-4376   _ki_rueckfall_melden
  8789-8796   _kick_cluster_gefunden
  8724-8786   _kick_cluster_weiter
  7182-7224   _kick_follower_count
  7166-7169   _kick_slug
  8694-8721   _kick_ws_pause
 28199-28208  _kickmod_boot
 11748-11765  _koerper_guard
 22988-22999  _kokoro_melden
 23002-23016  _kokoro_sagen
 27547-27550  _lagebild_discord_aufnahme
 27560-27564  _lagebild_kick_chat
 27553-27557  _lagebild_overlay
 27567-27569  _lagebild_spendenziel
 27534-27544  _lagebild_upload
 13602-13604  _latest_popularity
  2120-2129   _laufstand
 27722-27764  _laufstand_loop
 27160-27198  _leistung_erheben
 21730-21744  _leitungswacht_loop
  8262-8289   _link_video_senden
  9149-9160   _live_check_frist_melden
  9162-9189   _live_ende_global
 10177-10180  _live_melden
 10183-10206  _live_meldung_zustellen
  3121-3134   _live_ohne_stream
 21637-21686  _live_react_loop
 21299-21623  _live_react_worker
  9192-9208   _live_sitzung_fortsetzen
  3787-3901   _live_status_aufloesen
 19152-19163  _live_transcript_push
 21625-21635  _live_users
 19729-19799  _living_title_loop
 23790-23862  _local_backup_scan
  5175-5204   _lock_update
 11264-11287  _log_5xx
 27201-27233  _log_schleuse_pruefen
   867-874    _log_sicher
 15621-15633  _looks_like_codec_err
 15616-15618  _looks_like_source_expired
  8633-8642   _loop_erholt
  8599-8630   _loop_fehler
 13253-13262  _loop_heartbeat
 26934-26967  _loop_lag_monitor
 26981-27001  _loop_stockung_melden
 27004-27014  _loop_takt_starten
 13265-13338  _loop_watchdog_thread
 19046-19063  _loyalty_add
 19037-19043  _loyalty_get
 19066-19074  _loyalty_top
  5540-5559   _manual_status
  8937-8938   _mark_dead
 12583-12599  _marketing_loop
 25453-25467  _maybe_handle_command
 27866-27890  _maybe_hype_clip
 24204-24232  _meme_klassifizieren
 20858-20860  _meme_reel_an
 20863-20936  _meme_zusammenschnitt
  4711-4716   _migrate_columns
 25381-25391  _mod_gescheitert
 25680-25691  _mod_is_exempt
 28227-28243  _mod_schalter_laden
 25694-25699  _mod_warn_first
 13759-13778  _modlog
 13742-13756  _modlog_schreiben
  1137-1139   _multistream_targets
 28429-28469  _nachlauf_nachholen
  1593-1594   _nachlauf_pfad
  1597-1606   _nachlauf_vermerk
  3572-3608   _nachschlag_ytdlp
  8560-8561   _nc_create_subprocess_exec
  8564-8565   _nc_create_subprocess_shell
 26409-26418  _neustart_hinweis
 12697-12714  _news_loop
 13801-13803  _normalize_ingest
  2908-2925   _note_check_duration
 10119-10122  _notify_topic_name
  4312-4317   _nur_free
  4320-4324   _nur_free_sync
  4327-4364   _nur_lokal_sync
  3112-3118   _offline_ergebnis
 10755-10777  _offline_melden
  3611-3634   _ohne_url_melden
 19188-19196  _oracle_memories
 19483-19517  _oracle_memorize
 19199-19212  _oracle_persona
 19181-19185  _oracle_recent_text
 14207-14208  _ov_atomic_write
 14198-14200  _ov_bar
 18189-18201  _ov_clip_text
 14203-14204  _ov_oneline
 14297-14358  _overlay_kanalweit
 23142-23200  _overlay_push
 14526-14569  _overlay_render_size
 14361-14388  _overlay_sendebild_schreiben
 13870-13874  _overlay_session_reset
 23109-23111  _overlay_src_ok
 14217-14229  _overlay_takt
 18267-18284  _own_invites
 20005-20020  _parakeet_melden
 14521-14523  _parse_size
 15593-15602  _pause_avatar_feeder
  7899-7932   _pause_resume_cmd
 15149-15153  _pause_ruht
  2425-2469   _persist_refreshed_cookies
  2328-2360   _pick_checked_pull_proxy
 11445-11460  _pin_auth_value
 11552-11553  _pin_clear_fail
 11516-11519  _pin_global_gesperrt
 11466-11477  _pin_hmac_schluessel
 11522-11529  _pin_locked
 11532-11549  _pin_note_fail
 11480-11504  _pin_ok
 22890-22915  _piper_pick_model
 23019-23087  _piper_say
 13502-13537  _post_json_threaded
 14488-14506  _probe_video_size
  2214-2231   _proc_is_recorder
  7384-7395   _protokoll_loop
  7369-7381   _protokolle_kuerzen
 12332-12360  _proxy_pool_refresh_loop
  2294-2325   _proxy_report_recording
  9768-9852   _pruef_runde
  9727-9765   _pruefstand_melden
 27067-27078  _pruefung_verworfen
 13219-13221  _prune_stall_dumps
  2491-2497   _pull_proxy_still
 19878-19904  _push_notify
 11768-11770  _pwa_dir
 12181-12198  _quick_validate_proxy
 13568-13570  _quiet_hours_config
 11711-11744  _rate_guard
  3137-3165   _raumsperre_fragen
 19007-19013  _react_warn
  8462-8501   _reap_proc
 11398-11414  _rebinding_melden
 10504-10571  _rec_auto_abschalten
 10451-10501  _rec_frueh_getrennt
 10316-10396  _rec_kategorie_melden
 10399-10448  _rec_totstreak_fortschreiben
  2948-2970   _record_check_outcome
   862-864    _redact_stream_urls
 12259-12329  _refresh_proxy_pool
  2725-2816   _resolve_via_html
  3168-3364   _resolve_via_webcast_api_v2
  3432-3520   _resolve_via_ytdlp
 24987-25080  _resolve_youtube_ingest
  2701-2722   _resolver_stumm
  6917-6946   _reste_entfernen
 13853-13864  _restream_active_sources
 15156-15312  _restream_avatar_feeder_start
 15315-15325  _restream_avatar_feeder_stop
 21053-21191  _restream_chat_guardian
 14021-14106  _restream_chat_push
 14183-14193  _restream_chat_push_async
 14803-14820  _restream_chatbild_start
 28094-28149  _restream_durchreicher
 15575-15590  _restream_fueller_cmd
 14655-14781  _restream_html_overlay_start
 14823-14843  _restream_html_overlay_stop
 21966-21979  _restream_liste_abgleichen
 13812-13835  _restream_overlay_files
 21689-21724  _restream_platform_state
 21917-21960  _restream_resume_after_restart
 14137-14154  _restream_soll_schreiben
 14157-14180  _restream_status_schreiben
 15451-15525  _restream_tts_enqueue_wav
 14434-14482  _restream_tts_feeder
 14431-14432  _restream_tts_fifo_path
 15402-15433  _restream_tts_start
 15435-15449  _restream_tts_stop
 21747-21914  _restream_verify_loop
 23755-23767  _retention_loop
 23749-23752  _retention_scan
  3069-3071   _room_is_abo
  6651-6806   _run_ai_call
 13361-13374  _run_async_from_flask
 29204-29212  _run_selfcheck_and_exit
 23770-23781  _s3_client
  8969-9022   _safe_send
  9046-9108   _safe_send_eins
  5503-5519   _sample_net_throughput
 29184-29201  _sc_bericht
 29125-29181  _sc_dienste
 29032-29122  _sc_ki_und_stimme
 28983-29029  _sc_umgebung
  3014-3044   _schedule_next_check
 23705-23746  _scheduler_loop
  4719-4721   _schema_pk
 13377-13382  _scraper_session
 12759-12796  _sec_headers
  2685-2687   _select_stream_from_data_section
 28893-28980  _selfcheck
 10131-10165  _send_live_notice
  1510-1514   _should_defer_upload
 24297-24335  _shrink_for_discord
 11773-11806  _sicheres_ziel
 23585-23623  _sicherheits_erinnerung_loop
 27787-27804  _sign_health_check
 27807-27826  _sign_health_loop
  5259-5289   _sitzung_bestimmen
 22247-22260  _sparen_lage
  8577-8588   _spawn
 29639-29669  _spawn_from_flask
 27081-27087  _speicher_maps
 27090-27105  _speicher_pflegen
 28472-28492  _start_aufraeumen
 20220-20518  _start_chat_listener
 27046-27064  _start_gesperrt
 13341-13358  _start_loop_watchdog
 12645-12694  _stats_loop
 12624-12627  _stats_output_path
 12630-12642  _stats_write
 22975-22985  _stimme_laenge
 22927-22941  _stimme_saubern
 22948-22972  _stimme_schon_gesagt
 28337-28352  _stopp_einleiten
  9708-9724   _storage_cleanup_loop
 27846-27853  _story_for
  3963-3969   _stream_url_expiry
  3971-3976   _stream_url_ttl
 10735-10752  _stream_vorbei
 18234-18241  _streamer_persona_get
 23887-24047  _system_backup
 24056-24086  _system_backup_loop
 13179-13197  _task_auf_bot_schleife
 26583-26599  _telegram_befehlsmenue
  8645-8691   _telegram_polling_fehler
 26615-26650  _telegram_starten
  1609-1636   _telegram_ziele
 12133-12172  _test_proxy
 12555-12571  _testpush_resolve_live
 20947-20949  _text_schreiben
  9032-9043   _tg_abgelehnt_melden
  8229-8237   _tg_botname
  9025-9029   _tg_html_modus
  8187-8226   _tg_ki_dialog
 10224-10234  _tg_migriert_laden
 10220-10221  _tg_migriert_pfad
  8940-8961   _tg_sprache_setzen
  9993-10003  _tg_topics_load_into_mem
  9990-9991   _tg_topics_path
 10005-10012  _tg_topics_save
 19674-19702  _titel_setzen
 19705-19726  _titel_verteilen
 11417-11427  _token_ok
 10090-10106  _topic_anlegen
 10015-10022  _topic_forget
 13588-13599  _tracking_max_duration
  4989-5003   _tracking_remove_cleanup
  5020-5032   _tracking_resume_cleanup
  2022-2045   _try_attach_file_handler
 22917-22925  _tts_cleanup
 27506-27526  _tunnel_lage
 27667-27719  _tunnel_wacht_loop
 22418-22469  _twitch_channel_status
 25782-25836  _twitch_chat_loop
 24741-24754  _twitch_clip_versuchen
 25747-25763  _twitch_ereignis
 25626-25672  _twitch_eventsub_loop
 25730-25744  _twitch_kanal
 25766-25779  _twitch_lesen
 25718-25727  _twitch_zugang
 26421-26461  _update_lauf
 26404-26406  _update_neustart
  1572-1590   _upload_nach_neustart
  1740-1762   _upload_queue_abarbeiten
  1546-1570   _upload_queue_add
  1705-1713   _upload_queue_count
  1789-1833   _upload_queue_eintrag
  1516-1520   _upload_queue_load
  1836-1869   _upload_queue_nachher
  1506-1508   _upload_queue_path
  1690-1694   _upload_queue_remove
  1540-1544   _upload_queue_save
  1523-1538   _upload_queue_schreibbar
  1697-1703   _upload_queue_update
 10631-10666  _upload_rest_sichern
  1715-1737   _upload_window_loop
  8435-8442   _uptime_s
 13789-13798  _url_host
  3637-3735   _url_nachschlag
   945-949    _usage_record_claude
 27959-27981  _v37_pause_source
 27923-27933  _v37_restream_restart
 27936-27956  _v37_unpause_source
  8863-8907   _verbindung_verloren
  7264-7308   _viewer_sample_loop
  5292-5306   _volltext_ablegen
 11556-11559  _wants_html
  8445-8459   _warn_empty_env
 27313-27438  _watchdog_loop
 25231-25239  _wchat_thank_ok
 27634-27664  _werkzeug_wacht_loop
 19946-19984  _whisper_get_model
  8536-8544   _whisper_native_section
 18994-19000  _whisper_pool
 20110-20144  _whisper_segments
 19986-20002  _whisper_stumm
 20023-20107  _whisper_transcribe
 14270-14294  _write_restream_overlay
 14232-14267  _write_restream_overlay_async
 25994-26039  _youtube_api_chat_loop
 22472-22566  _youtube_api_status
 22569-22641  _youtube_channel_status
 26042-26195  _youtube_chat_loop
 24757-24782  _youtube_clip_versuchen
 25086-25099  _youtube_restream_autoconfig
 25102-25126  _youtube_restream_autoconfig_inner
 25196-25228  _youtube_send
 22709-22750  _youtube_set_channel
 25129-25163  _yt_access_token
 24955-24984  _yt_api_get
 25902-25924  _yt_api_nachricht
 25881-25899  _yt_bezahlt
 25930-25991  _yt_chat_lesen
 25166-25184  _yt_live_chat_id
 25863-25865  _yt_loeschen
 25839-25850  _yt_moderieren
 25871-25878  _yt_seit
 25192-25193  _yt_sendrate_cfg
 25853-25860  _yt_timeout
  3411-3412   _ytdlp_detect_available
  3427-3429   _ytdlp_einzeln
  3414-3425   _ytdlp_note_result
 13224-13226  _zombie_child_count
  7227-7261   _zuschauer_holen
 27140-27157  _zustand_kennzahlen
  8309-8333   about
  4902-4906   add_ai_log_entry
  5314-5411   add_recording
  4958-4981   add_tracking
  6809-6842   ai
  4467-4566   ai_chat
  4666-4676   ai_history_append
  4678-4683   ai_history_clear
  4655-4664   ai_history_load
  4640-4653   ai_rate_limit_check
  6871-6879   aireset
 19350-19369  azrael_chat
 26200-26303  brain_cmd
  3979-3984   build_recording_cmd
  4984-4987   bulk_add_trackings
  7576-7640   bulkadd
  9855-9973   check_all_trackings
  5035-5047   claim_live_transition
 18303-18926  class KickModerator
 15636-18077  class RestreamManager
  5207-5208   class _AufnahmeLockVerloren
  8799-8860   class _KickClusterSuche
 12443-12485  classify_proxy_anonymity
  6949-7009   cleanup
  5784-5790   cleanup_old_recordings
  5232-5239   clear_recording
 24785-24806  clip_moment
  7774-7850   cookies_cmd
  7853-7896   cookies_datei_cmd
  4949-4955   count_trackings_for_chat
  4887-4900   decide_preferred_recorder
  6309-6456   diag
 26464-26526  einnahmen_cmd
  4848-4864   finish_recording_attempt
  5008-5010   get_all_active_trackings
  5413-5416   get_all_recordings
  4826-4829   get_archive_entry
  2531-2536   get_cookie_health
  5483-5489   get_event_log
  4871-4885   get_last_recording_attempt
  3738-3780   get_live_status
  5494-5497   get_priority_poll_interval
  4866-4869   get_recent_recording_attempts
  5418-5421   get_recording_by_id
  4156-4185   get_redis
  5778-5782   get_storage_stats
  5533-5535   get_tiktok_status_distribution
  5049-5058   get_tracking_state
  5005-5006   get_trackings_for_group
 10780-11230  handle_recording_finished
 26575-26580  hilfe_cmd
  4734-4799   init_db
  6060-6098   live
  9111-9141   live_check_worker
  4240-4287   llm_chat
  4397-4438   llm_chat_sync
  4382-4394   llm_list_models
  5442-5475   log_event
  2148-2181   log_recording_failure
  8046-8103   logs_cmd
 28616-28883  main
  6845-6868   on_ai_media
  8180-8184   on_ai_reply
  8292-8306   on_azrael_mention
  8338-8370   on_callback
 10279-10297  on_chat_migration
  8246-8259   on_link_video
 19375-19480  oracle_handle
  7935-7938   pause_tracking
  5833-5838   profile_keyboard
  6013-6057   quelle
  7997-8043   quota
  9631-9705   reaper_loop
  5529-5531   record_tiktok_status
  6884-6914   recstatus
  4187-4195   redis_get_json
  4198-4204   redis_set_json
 26602-26612  report_cmd
 12488-12490  report_proxy_result
  2819-2861   resolve_tiktok_live_stream
  7941-7944   resume_tracking
 26653-26914  run_bot
 13076-13170  run_flask
  4909-4915   save_tiktok_check
  5211-5230   set_recording_file
  5013-5017   set_tracking_paused
 26560-26572  spenden_cmd
 10303-10314  split_and_send_video
  5923-5965   start
  4832-4846   start_recording_attempt
  7012-7050   stats
  5702-5755   stop_manual_recording
  7947-7994   stoprec
  7643-7673   suche_cmd
  7151-7159   summary_cmd
  8106-8177   sysres
  6458-6602   teststream
  5967-6008   tiktok
  7714-7771   topusers
  6146-6208   track
  6114-6143   track_exact
  6240-6307   tracklist
  5562-5700   trigger_manual_recording
  5137-5172   try_acquire_recording_lock
 26529-26557  unpause_cmd
  6210-6238   untrack
 26358-26401  update_cmd
```

## nc/ — öffentliche Symbole

```
__init__.py            —
aacreparatur.py        asc_lc, class KeinTonkopf, class Tonkopf, dekodiert, gepolstert, kandidaten, reparieren, tonkopf
abo.py                 room_is_abo
abwehrlage.py          auswerten, configure, crowdsec_status, crowdsec_via_lapi, cscli_bin, cscli_path, darf_journal_lesen, ssh_angriffe, sudo_hinweis
admod.py               build_allowlist, eigene_domain, eigene_kanaele, erkennen, fremder_kanal, kanalseite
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
ausschnitt.py          aufraeumen, beginn, class GehtNicht, cmd, ordner, quelle_von, schneiden, vergessen, ziel
avatarfigur.py         befehl, fehlend, figur, gueltig, lage, luecken, pfad, roh, ueberstimmt
avatarloop.py          blinzeln, einsetzen, kacheln, koerper, mund_pruefen, ruhe_seit, schleife, zeilen, zustand
azraelkontext.py       ausfall, block, fakten, letzte_erinnerung, nachricht, restream_quellen, sicher, streamer_waehlen
azraelstate.py         configure, flag, haken, personas_load, personas_path, personas_save
backupcfg.py           aktiv, lokal, lokal_dir, recordings_retain_days, retention_days, s3, s3_bucket, s3_endpoint, s3_konfiguriert, s3_zugang, sys_backup, sys_hour, sys_keep
badwords.py            alltag, banned_path, configure, fetch_ldnoobw_de, learned_path, load_banned, load_learned, save_banned, save_learned, treffer
bandbreite.py          messen
befehle.py             beschreibung, discord_nativ, discord_ueber_tg, fuer, hilfe_text, pruefen, telegram_handler
beobachtungsdienst.py  fuer_deck, grafana_jetzt, grafana_lage, grafana_unit, grund_text, installiert, prometheus_jetzt, prometheus_lage, selbstheilung_erlaubt, steuern
beobachtungslage.py    grafana, lage, prometheus
betriebslage.py        abschiedswache, bereit, bewerten, haengende_threads, sichern_beim_stopp, stopp_beginnt, stoppt
binresolve.py          resolve
botctx.py              class BotKontext
brainstate.py          history_for, record, stall, stream_recent
cfgnorm.py             normalize_audio, normalize_cohost, normalize_gate, normalize_highlights, normalize_quiet_hours, normalize_sendrate
cfgstore.py            aendern, class FalscheForm, get, lesen, set_, upsert
channels.py            chat_anhaengen, chat_ausduennen, chat_eintraege, configure_chat, gehoert_in_kasten, letzte_zeit, quelle_aktiv, restream_active, yt_sendrate_cfg
chatbild.py            an, beenden, lage, starten
chatfolge.py           entscheide
chatnachtrag.py        beilage_lesen, beilage_zu, datei_ersetzt, eingearbeitet, ensure_schema, erledigt, fehlversuch, ist_beilage, lesen, offene, stempel, unveraendert, vormerken
chatweg.py             class Chatweg, class Haken, class Kanal, class Nachricht, epoche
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
fundclip.py            anmelden, aus_knopf, ausfuehren, configure, gruppen, knoepfe, lage, meldung, starten, unterschrift, verwerfen
gegendruck.py          abgewiesen, deckel_auto, fd_grenze_anheben, fd_lage, freigeben, lage, reservieren, reserviert, start_entscheiden, verworfen, zuruecksetzen
geocache.py            anreichern, get, groesse, leeren, put
geoip.py               ist_privat, lookup
geschuetzt.py          lage, ruhend, vermerken, verschlossen, zuruecksetzen
hausrecht.py           class Befund, class Buch, class Echo, class Entscheid, class Gesehen, grundtext, pruefen, warntext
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
kickapi.py             app_token, broadcaster_id, channel_info, class PusherGeschlossen, configure, loeschen, naechster_cluster, naechster_key, oauth_exchange, pusher_fehler, pusher_lage, pusher_pause, pusher_url, schliessgrund, search_category, send_message, slug, timeout_user, update_channel, user_token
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
leitungswacht.py       dauer, messen, nachschlagen, satz, unerreichbar, zeile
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
modheuristics.py       caps_ratio, count_links, count_mentions, escalation_minutes, escalation_step, flood_reason, is_caps_spam, is_exempt, kick_roles, ohne_emotes, prune_history, prune_infractions, resolve_exempt, stateless_reason, twitch_roles, youtube_rollen
modki.py               frage, lies_klassifikation, lies_schimpfwoerter
modspeicher.py         laden, pruefen, sichern
modstats.py            ist_moderation, plattform, quellen, sql_bedingung, verdichte, zaehlt
mundpegel.py           class Pegel, class Signalton, entscheiden, glaetten, huellkurve, juengste, modus, stufe, text_lage, text_takte, versatz_s
netstat.py             sum_bytes, throughput_kbps
netzbild.py            bauen
neustart.py            eingetragen, haengende, haengende_manuelle, laufend, nachlauf_fertig, nachlauf_merken, nachlauf_ziele, rest_beenden, sitzungsbeginn, versuche_schliessen, zeiten
news.py                abgelehnt, absaetze, aktive_agenten, azrael_creator_take, build_items, class NewsConfig, class NewsState, collect_facts, config, configure, creator_activity, creator_dossier_generate, creator_facts_line, enabled, generate, item_id, merge, output_path, phrase, phrase_impl, read_items, render_json, should_generate, state, state_save, write_items
notes.py               add_annotation, delete_annotation, set_recording_note, set_tracking_notes, toggle_bookmark
oauthpage.py           kick, twitch
oauthredirect.py       configure, public_base_url, redirect_env, redirect_public, redirect_source, redirect_uri
oeffentlichestats.py   configure, public_stats
outcomes.py            get_outcome_breakdown
overlaybrowser.py      browser_cmd, class Dauerbrowser, class OverlayBrowserFehler, class SeiteNichtErreichbar, fifo_schreiben, gruppe_befund, lage, png_vollstaendig, schrittbetrieb, teilen
overlayeinst.py        laden, lesen, setzen, zustand
overlaytext.py         alert_fuer, configure, follow_zeile, gehoert_zu, latest_popularity, ov_atomic_write, ov_bar, ov_oneline, overlay_src_ok, overlay_url, quelle_zeile, reaktion_fuer, ziele
paketlage.py           abgeloest, befunde, entfernbar, fassung, grenzen, installiert, melden, nachzuziehen, verlangt_von
parakeetarbeiter.py    fenster, main, stuecke
parakeetdienst.py      an, anzeige, argumente, engine, folge, installiert, lage, messen, threads, transkribieren, zeitlimit
pausenbild.py          art, class BildUngueltig, configure, datei, eigenes, entfernen, lage, masse, ordner, speichern, waehlen
persona.py             —
piper_voices.py        available, bin_pfad, configure, data_dir, list_voices, resolve, resolve_model_path, roots, voice_dirs, voice_roots
piperarbeiter.py       main
piperdienst.py         an, beenden, lage, sprechen
plattformlage.py       abhilfe, abhilfe_moderation, befunde, erfolg, fehler, leeren
preflight.py           configure
probearbeiter.py       laden
probestart.py          noetig, pruefen
procdiag.py            dump_all_threads, prune_stall_dumps, zombie_child_count
profildetail.py        datum, felder, kennzahlen, kontotyp, verlauf
protokollpflege.py     class Regel, deckeln, kuerzen, pflegen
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
restreamcfg.py         active_platforms, aktiv, bruecke, bruecke_luecke, bruecke_offline, chat_src_ok, dauersendung, discord_invite, enabled, fueller_ruhe, ingest, key_gesetzt, kick_channel_url, overlay, pause_avatar, pause_titel, selbstheilung, stall_timeout, verify, verify_karenz, verify_misses, verify_takt, yt_oauth_configured, ziel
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
tcpmessung.py          inodes, verbindungen, zerlegen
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
twitchereignisse.py    abonnieren, class Abgelehnt, kanal_id, laufen, sitzung
twitchirc.py           class Abgelehnt, class Anmeldewacht, class AnmeldungAbgelehnt, class Leitung, class Umzug, nachricht, zerlegen
twitchoauth.py         access_token, authorize_url, configure, create_clip, exchange_code, forget, kann_loeschen, loeschen, login_name, search_category, status, timeout_user, update_channel, verwerfen
updater.py             aenderungen, ausfuehrbar_im_archiv, build_plan, check, ci_lage, class NichtBereit, class Plan, class UpdaterConfig, commit_zip_url, configure, describe, download_zip, is_protected, job_state, list_backups, local_head, local_state, normalize, rechte_angleichen, remote_head, repo_url, rollback, rueckweg, run_update, settings, sha256_bytes, sha256_file, short_sha, start_update, strip_archive_root, zip_url
updatetext.py          ergebnis, stand, zurueck
uploadschlange.py      angekommen, beiseite, class SchlangeUnlesbar, faellig, gleicher, lesen, nach_versuch, pause_s
usage.py               configure, estimate_tokens, flush, record, snapshot
util.py                datei_in
version.py             build_stamp, changelog, current, latest, summary_line
videoteil.py           configure, dauer, dauer_aus_kopf, in_arbeit, ist_kaputter_container, ist_rest, kopier_teilen, messen, neu_kodieren, platz_reicht, reparieren, teile, teile_entfernen, ton_fehler, wegwerfen, zeitstempel_richten, zu_gross
volltext.py            ablegen, bloecke, datum, ensure_schema, entfernen, falten, hervorheben, lage, muster, nachlesen, nachtragen, suchen, telegram_antwort, telegram_html, uhrzeit, zeilenmarke, zerlegen, zitat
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
zielleitung.py         class Leitungen, class Zeilenfilter, url_port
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
