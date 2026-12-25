# NIGHTCRAWLER — Navigationskarte

Erzeugt von `python tools/ncpatch.py map`. Nach jeder Änderung an
Routen, Slash-Commands oder Top-Level-Funktionen neu erzeugen.
Zahlen sind Zeilennummern für `ncpatch show` / `ncpatch sym`.

## Flask-Routen in bot.py (34)

```
 11895  GET              /                                                dashboard
 13426  GET              /api/abo/status                                  api_abo_status
 13407  DELETE           /api/annotations/<int:aid>                       api_annotation_delete
 12512  GET              /api/automation/status                           api_automation_status
 12534  POST             /api/automation/toggle                           api_automation_toggle
 22856  GET              /api/channel/categories                          api_channel_categories
 22862  POST             /api/channel/set                                 api_channel_set
 22705  GET              /api/channels/status                             api_channels_status
 22413  GET/DELETE       /api/clip/<fn>                                   api_clip_file
 22396  GET              /api/clips                                       api_clips
 22442  POST/DELETE      /api/clips/clear                                 api_clips_clear
 22342  GET              /api/debug/threads                               api_debug_threads
 13412  GET              /api/events                                      api_events
 12903  GET              /api/events/stream                               api_events_stream
 12749  GET              /api/health                                      api_health
 22373  POST             /api/highlights/config                           api_highlights_config
 11825  POST             /api/login                                       dashboard_login_submit
 13644  GET/POST         /api/notifications/quiet-hours                   api_quiet_hours
 12832  GET              /api/notify/status                               api_notify_status
 12843  POST             /api/notify/test                                 api_notify_test
 13480  GET              /api/proxy/heatmap                               api_proxy_heatmap
 13457  GET              /api/proxy/trend                                 api_proxy_trend
 22460  GET              /api/tts/<fn>                                    api_tts_file
 23290  GET              /api/upload_window                               api_upload_window
 13005  GET              /archive/<int:eid>/download                      archive_download
 13031  GET              /download/<int:recording_id>                     download
 12964  GET              /health                                          health
 22211  GET              /healthz                                         healthz
 11816  GET              /login                                           dashboard_login_page
 11850  GET              /logout                                          dashboard_logout
 11857  GET              /manifest.webmanifest                            pwa_manifest
 23271  GET              /overlay                                         overlay_page
 11881  GET              /pwa-icon-<variant>.png                          pwa_icon
 11867  GET              /sw.js                                           pwa_service_worker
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
   326  POST             /api/overlay/config                              api_overlay_config   [nc/routes/overlay.py]
   293  POST             /api/overlay/event                               api_overlay_event   [nc/routes/overlay.py]
   180  GET              /api/overlay/state                               api_overlay_state   [nc/routes/overlay.py]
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
   281  GET              /api/stats/timeline                              api_stats_timeline   [nc/routes/stats.py]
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
   142  GET              /overlay/chat                                    overlay_chatbild   [nc/routes/overlay.py]
   157  GET              /overlay/chat.json                               overlay_chatbild_daten   [nc/routes/overlay.py]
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
  3291-3317   _disc_automod_check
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

## Top-Level-Symbole in bot.py (671 Funktionen, 4 Klassen)

```
 28320-28342  _abbruch_datenbank_unlesbar
  3068-3069   _abo_key
  3089-3107   _abo_probe_dump
 28582-28598  _abschied_wachen
 28601-28619  _abschluss
 28463-28500  _absturz_reste_sichern
 18303-18312  _ad_allowlist
 19329-19335  _agent_for
 19338-19354  _ai_telemetry
 19982-20000  _alert
 23716-23766  _alert_monitor_loop
 20728-20785  _alte_beilagen_einsammeln
 24153-24215  _announce_loop
  4020-4030   _anthropic_key
  4033-4035   _anthropic_model
 11323-11326  _arg_int
  3060-3065   _as_dict
 27985-27994  _async_exc_handler
 20205-20227  _audio_tap_cmd
 21297-21356  _audio_tap_melden
 20241-20265  _audio_tap_sammler
 24488-24537  _aufnahme_an_server
 10675-10717  _aufnahme_beim_stopp_sichern
 20670-20691  _aufnahme_chat_ausklang
 20651-20667  _aufnahme_chat_beginnen
 20813-20834  _aufnahme_chat_dienst
 21038-21110  _aufnahme_chat_einarbeiten
 20646-20648  _aufnahme_chat_modus
 20837-20886  _aufnahme_chat_nachtrag
 20694-20725  _aufnahme_chat_vormerken
 20804-20810  _aufnahme_chat_wecken
 27097-27099  _aufnahme_deckel
 20889-20915  _aufnahme_fertigmachen
 24402-24471  _aufnahme_nach_discord
  1767-1788   _aufnahme_nachbereiten
 10720-10738  _aufnahme_platz_frei
 10580-10634  _aufnahme_verteilen
 28429-28460  _aufnahmen_abschliessen
 28345-28408  _aufraeumen
 18288-18300  _aussprechen
 11615-11684  _auth_cookie
 11569-11611  _auth_guard
  2288-2293   _auto_on
 22042-22068  _auto_restream_loop
 15394-15427  _avatar_figur_anwenden
 14993-15006  _avatar_figur_melden
 15356-15391  _avatar_figur_tauschen
 14948-14990  _avatar_frames_laden
 15009-15047  _avatar_mund_laden
 15050-15066  _avatar_mundlage
  1336-1353   _avatar_pfade
 15069-15083  _avatar_satz_fehlt
 15161-15174  _avatar_satz_holen
 15151-15158  _avatar_satz_kennung
 15086-15148  _avatar_satz_laden
 25416-25419  _azrael_angesprochen
 18338-18351  _azrael_brain_kontext
 25584-25604  _azrael_broadcast_reply
 25367-25398  _azrael_chat_reply
 25339-25364  _azrael_chat_should_reply
 25497-25499  _azrael_gate_cfg
  4576-4592   _azrael_ki
 19357-19371  _azrael_live_state
  4595-4618   _azrael_lokal
 23154-23168  _azrael_overlay_state
 19413-19421  _azrael_persona_kern
 19888-19945  _azrael_proactive_loop
 25401-25413  _azrael_quote
 19184-19223  _azrael_reaction_to_chats
 25502-25509  _azrael_reply_all_chats
  4621-4636   _azrael_schweigt_melden
 25326-25336  _azrael_self_names
 25580-25581  _azrael_send_to
 14909-14945  _azrael_spricht
 15556-15569  _azrael_stimme_stumm
 19377-19410  _azrael_system
 23848-23851  _backup_active
 23929-23942  _backup_loop
  5867-5890   _betreiber_pruefen
 27190-27194  _betrieb
 28058-28067  _brain_crowdsec_snap
 28226-28229  _brain_db_health
 26389-26429  _brain_fragen
 23637-23646  _brain_growth_loop
 12024-12051  _brain_growth_snapshot
  2979-3013   _brain_hint_delay
 28130-28165  _brain_moderation_snap
  7109-7137   _brain_notify
 28232-28254  _brain_recording_snap
 28070-28127  _brain_restream_health
 28257-28270  _brain_tiktok_status_snap
 12878-12899  _browser_push
 14537-14546  _bruecke_leinwand
 15637-15641  _build_restream_cmd
  5893-5920   _can_stop_tracking
  2399-2421   _capture_set_cookies
 13510-13513  _cfg_get
 13516-13518  _cfg_set
 22813-22852  _channel_set_all
 25439-25442  _chat_antworten
 25422-25436  _chat_azrael
 13953-13956  _chat_connected
 13959-13975  _chat_disconnected
 20798-20801  _chat_einarbeiten_async
 19617-19637  _chat_hype
 10030-10060  _chat_is_forum
 25461-25491  _chat_ki_einstufen
 20612-20640  _chat_listener_abbauen
 19640-19652  _chat_meme_pruefen
 10243-10278  _chat_migriert
 10281-10282  _chat_migriert_async
 13989-13991  _chat_sanitize
 25539-25571  _chat_senden
 25574-25577  _chat_senden_ok
 13938-13950  _chat_stat
  4448-4460   _check_ai_models_sync
 12219-12262  _classify_pool_anonymity
   954-976    _claude_chat_sync_metered
 11368-11374  _client_ip
 24965-24979  _clip_chat_ass
 24299-24345  _clip_prune
 24348-24358  _clip_recfile_for
 24876-24953  _clip_schneiden
 24982-24988  _clip_should_velocity
 24540-24626  _clip_to_discord
 20999-21004  _clips_abwarten
  4230-4239   _close_ai_session
 25635-25644  _cohost_broadcast
 25620-25621  _cohost_cfg
 25672-25684  _cohost_fire_highlight
 25624-25632  _cohost_gate
 25647-25669  _cohost_highlight
  7518-7579   _cookie_alarm_loop
  2489-2490   _cookie_autofetch_info
  2473-2477   _cookie_autorefresh_info
 27655-27677  _cookie_bezug_loop
 27680-27705  _cookie_bezug_runde
  2376-2380   _cookie_header
 11377-11382  _cookie_sicher
  2502-2516   _cookies_selbst_holen
  4726-4728   _create_index_safe
  7404-7431   _daily_summary_loop
  3546-3571   _darf_ytdlp_nachschlagen
 13046-13067  _dashboard_adresse
 11397-11401  _dashboard_hostnamen
  1659-1689   _dashboard_trackings_umziehen
 24956-24962  _datei_weg
 23690-23713  _db_maintenance_loop
  7325-7372   _db_vacuum_loop
 13070-13079  _deck_intern_url
  1966-1977   _diag_path_owner
 19707-19752  _director_finalize
 21287-21294  _director_for
 19656-19704  _director_mark
 24778-24781  _disc_state_get
 24784-24799  _disc_state_set
 24474-24485  _discord_aufnahme_gilden
 23618-23627  _discord_bot_starten
 23581-23592  _discord_einladung_merken
 23630-23634  _discord_invite
 23595-23615  _discord_kontext
 24739-24775  _discord_live_thread
 19948-19954  _discord_notify
 23553-23578  _discord_ops_alert
 24637-24735  _discord_post_user
 24218-24224  _discord_stop
  7434-7515   _disk_alarm_loop
 27526-27577  _disk_autoclean
 27841-27854  _disk_guard_loop
 14888-14895  _drossel_hoeher
 14884-14885  _drossel_stufe
 14898-14906  _drossel_zuruecksetzen
 13248-13250  _dump_all_threads
 27197-27211  _einstellungen_startzeile
  2548-2629   _ensure_cookie_file_netscape
 10131-10134  _ensure_notify_topic
 12369-12406  _ensure_proxy_ready
 10070-10093  _ensure_topic
   792-794    _env_int
   797-799    _env_int_range
 19973-19979  _event_webhook
 13736-13749  _evolution_loop
  6616-6650   _extract_file_payload
  1641-1656   _fanout_ziele
 28622-28687  _fatal_vom_botteil
 27102-27117  _fd_grenze_anheben
  5431-5441   _fehler_text
 11314-11320  _feld_falsch_handler
 12118-12136  _fetch_proxy_list
 20581-20609  _fetch_tiktok_room_id
   879-882    _ff_cmd
 21012-21035  _ffprobe_masse
 14812-14828  _fifo_schreiber_wecken
 14600-14605  _find_chromium
  3941-3943   _find_external_recorder
  2692-2694   _find_stream_urls
 13559-13584  _fire_webhooks
  8553-8563   _fork_safe
   987-1000   _freeai_chat_sync_metered
  7712-7717   _fundclip_in_den_chat
  7692-7709   _fundclip_knopf
  7682-7689   _fundclip_senden
 19240-19247  _gesprochen_notieren
  4218-4227   _get_ai_session
  8381-8421   _get_live_info
  3389-3396   _get_resolve_semaphore
  9217-9635   _handle_single_tracking
 27310-27312  _hb
 27315-27332  _hb_while
 22327-22338  _healthz_fuer_aufrufer
 27356-27384  _heap_zurueckgeben
 11688-11705  _herkunft_guard
 14003-14005  _highlight_cfg
 14008-14037  _highlight_observe
 13082-13092  _htmlov_basis_url
 14672-14680  _htmlov_bild_schreiben
 14641-14669  _htmlov_dauerbrowser
 14620-14638  _htmlov_screenshot_cmd
 14608-14617  _htmlov_url
 20267-20277  _httpx_proxy
 13592-13604  _in_quiet_hours
 28285-28298  _init_db_oder_abbruch
 29289-29320  _install_fast_eventloop
 13253-13269  _install_faulthandler
 22088-22097  _intel_ensure_schema
 22176-22207  _intel_index_loop
 22109-22126  _intel_index_one
 22142-22173  _intel_index_runde
 22100-22106  _intel_semantic
  5845-5865   _is_authorized
  8920-8941   _is_dead
  2188-2195   _is_process_running
  7139-7146   _is_quiet_hours
  1489-1498   _is_upload_window
  5243-5258   _iso
 11385-11394  _ist_lokal
 25516-25517  _ist_orakel_befehl
 11297-11310  _json_error_handler
  6102-6113   _kein_handle_text
  4292-4311   _ki_nach_deckwahl
  4369-4378   _ki_rueckfall_melden
  8795-8802   _kick_cluster_gefunden
  8730-8792   _kick_cluster_weiter
  7188-7230   _kick_follower_count
  7172-7175   _kick_slug
  8700-8727   _kick_ws_pause
 28273-28282  _kickmod_boot
 11754-11771  _koerper_guard
 23048-23059  _kokoro_melden
 23062-23076  _kokoro_sagen
 27621-27624  _lagebild_discord_aufnahme
 27634-27638  _lagebild_kick_chat
 27627-27631  _lagebild_overlay
 27641-27643  _lagebild_spendenziel
 27608-27618  _lagebild_upload
 13621-13623  _latest_popularity
  2122-2131   _laufstand
 27796-27838  _laufstand_loop
 27234-27272  _leistung_erheben
 21790-21804  _leitungswacht_loop
  8268-8295   _link_video_senden
  9155-9166   _live_check_frist_melden
  9168-9195   _live_ende_global
 10183-10186  _live_melden
 10189-10212  _live_meldung_zustellen
  3123-3136   _live_ohne_stream
 21697-21746  _live_react_loop
 21359-21683  _live_react_worker
  9198-9214   _live_sitzung_fortsetzen
  3789-3903   _live_status_aufloesen
 19226-19237  _live_transcript_push
 21685-21695  _live_users
 19813-19885  _living_title_loop
 23854-23926  _local_backup_scan
  5177-5206   _lock_update
 11270-11293  _log_5xx
 27275-27307  _log_schleuse_pruefen
   869-876    _log_sicher
 15649-15661  _looks_like_codec_err
 15644-15646  _looks_like_source_expired
  8639-8648   _loop_erholt
  8605-8636   _loop_fehler
 13272-13281  _loop_heartbeat
 27008-27041  _loop_lag_monitor
 27055-27075  _loop_stockung_melden
 27078-27088  _loop_takt_starten
 13284-13357  _loop_watchdog_thread
 19120-19137  _loyalty_add
 19111-19117  _loyalty_get
 19140-19148  _loyalty_top
  5542-5561   _manual_status
  8943-8944   _mark_dead
 12589-12605  _marketing_loop
 25520-25536  _maybe_handle_command
 27940-27964  _maybe_hype_clip
 24268-24296  _meme_klassifizieren
 20918-20920  _meme_reel_an
 20923-20996  _meme_zusammenschnitt
  4713-4718   _migrate_columns
 25448-25458  _mod_gescheitert
 25749-25760  _mod_is_exempt
 28301-28317  _mod_schalter_laden
 25763-25768  _mod_warn_first
 13778-13797  _modlog
 13761-13775  _modlog_schreiben
  1139-1141   _multistream_targets
 28503-28543  _nachlauf_nachholen
  1595-1596   _nachlauf_pfad
  1599-1608   _nachlauf_vermerk
  3574-3610   _nachschlag_ytdlp
  8566-8567   _nc_create_subprocess_exec
  8570-8571   _nc_create_subprocess_shell
 26483-26492  _neustart_hinweis
 12703-12720  _news_loop
 13820-13822  _normalize_ingest
  2910-2927   _note_check_duration
 10125-10128  _notify_topic_name
  4314-4319   _nur_free
  4322-4326   _nur_free_sync
  4329-4366   _nur_lokal_sync
  3114-3120   _offline_ergebnis
 10761-10783  _offline_melden
  3613-3636   _ohne_url_melden
 19262-19270  _oracle_memories
 19567-19601  _oracle_memorize
 19273-19286  _oracle_persona
 19255-19259  _oracle_recent_text
 14235-14236  _ov_atomic_write
 14226-14228  _ov_bar
 18225-18237  _ov_clip_text
 14231-14232  _ov_oneline
 14325-14386  _overlay_kanalweit
 23203-23264  _overlay_push
 14554-14597  _overlay_render_size
 14389-14416  _overlay_sendebild_schreiben
 13889-13893  _overlay_session_reset
 23170-23172  _overlay_src_ok
 14245-14257  _overlay_takt
 18318-18335  _own_invites
 20064-20079  _parakeet_melden
 14549-14551  _parse_size
 15621-15630  _pause_avatar_feeder
  7905-7938   _pause_resume_cmd
 15177-15181  _pause_ruht
  2427-2471   _persist_refreshed_cookies
  2330-2362   _pick_checked_pull_proxy
 11451-11466  _pin_auth_value
 11558-11559  _pin_clear_fail
 11522-11525  _pin_global_gesperrt
 11472-11483  _pin_hmac_schluessel
 11528-11535  _pin_locked
 11538-11555  _pin_note_fail
 11486-11510  _pin_ok
 22950-22975  _piper_pick_model
 23079-23148  _piper_say
 13521-13556  _post_json_threaded
 14516-14534  _probe_video_size
  2216-2233   _proc_is_recorder
  7390-7401   _protokoll_loop
  7375-7387   _protokolle_kuerzen
 12338-12366  _proxy_pool_refresh_loop
  2296-2327   _proxy_report_recording
  9774-9858   _pruef_runde
  9733-9771   _pruefstand_melden
 27141-27152  _pruefung_verworfen
 13238-13240  _prune_stall_dumps
  2493-2499   _pull_proxy_still
 19958-19970  _push_notify
 11774-11776  _pwa_dir
 12187-12204  _quick_validate_proxy
 13587-13589  _quiet_hours_config
 11717-11750  _rate_guard
  3139-3167   _raumsperre_fragen
 19081-19087  _react_warn
  8468-8507   _reap_proc
 11404-11420  _rebinding_melden
 10510-10577  _rec_auto_abschalten
 10457-10507  _rec_frueh_getrennt
 10322-10402  _rec_kategorie_melden
 10405-10454  _rec_totstreak_fortschreiben
  2950-2972   _record_check_outcome
   864-866    _redact_stream_urls
 12265-12335  _refresh_proxy_pool
  2727-2818   _resolve_via_html
  3170-3366   _resolve_via_webcast_api_v2
  3434-3522   _resolve_via_ytdlp
 25054-25147  _resolve_youtube_ingest
  2703-2724   _resolver_stumm
  6923-6952   _reste_entfernen
 13872-13883  _restream_active_sources
 15184-15340  _restream_avatar_feeder_start
 15343-15353  _restream_avatar_feeder_stop
 21113-21251  _restream_chat_guardian
 14040-14134  _restream_chat_push
 14211-14221  _restream_chat_push_async
 14831-14848  _restream_chatbild_start
 28168-28223  _restream_durchreicher
 15603-15618  _restream_fueller_cmd
 14683-14809  _restream_html_overlay_start
 14851-14871  _restream_html_overlay_stop
 22026-22039  _restream_liste_abgleichen
 13831-13854  _restream_overlay_files
 21749-21784  _restream_platform_state
 21977-22020  _restream_resume_after_restart
 14165-14182  _restream_soll_schreiben
 14185-14208  _restream_status_schreiben
 15479-15553  _restream_tts_enqueue_wav
 14462-14510  _restream_tts_feeder
 14459-14460  _restream_tts_fifo_path
 15430-15461  _restream_tts_start
 15463-15477  _restream_tts_stop
 21807-21974  _restream_verify_loop
 23819-23831  _retention_loop
 23813-23816  _retention_scan
  3071-3073   _room_is_abo
  6653-6812   _run_ai_call
 13380-13393  _run_async_from_flask
 29278-29286  _run_selfcheck_and_exit
 23834-23845  _s3_client
  8975-9028   _safe_send
  9052-9114   _safe_send_eins
  5505-5521   _sample_net_throughput
 29258-29275  _sc_bericht
 29199-29255  _sc_dienste
 29106-29196  _sc_ki_und_stimme
 29057-29103  _sc_umgebung
  3016-3046   _schedule_next_check
 23769-23810  _scheduler_loop
  4721-4723   _schema_pk
 13396-13401  _scraper_session
 12775-12815  _sec_headers
  2687-2689   _select_stream_from_data_section
 28967-29054  _selfcheck
 10137-10171  _send_live_notice
  1512-1516   _should_defer_upload
 24361-24399  _shrink_for_discord
 11779-11812  _sicheres_ziel
 23649-23687  _sicherheits_erinnerung_loop
 27861-27878  _sign_health_check
 27881-27900  _sign_health_loop
  5261-5291   _sitzung_bestimmen
 22307-22320  _sparen_lage
  8583-8594   _spawn
 29713-29743  _spawn_from_flask
 27155-27161  _speicher_maps
 27164-27179  _speicher_pflegen
 28546-28566  _start_aufraeumen
 20279-20578  _start_chat_listener
 27120-27138  _start_gesperrt
 13360-13377  _start_loop_watchdog
 12651-12700  _stats_loop
 12630-12633  _stats_output_path
 12636-12648  _stats_write
 23035-23045  _stimme_laenge
 22987-23001  _stimme_saubern
 23008-23032  _stimme_schon_gesagt
 28411-28426  _stopp_einleiten
  9714-9730   _storage_cleanup_loop
 27920-27927  _story_for
  3965-3971   _stream_url_expiry
  3973-3978   _stream_url_ttl
 10741-10758  _stream_vorbei
 18270-18277  _streamer_persona_get
 23951-24111  _system_backup
 24120-24150  _system_backup_loop
 13198-13216  _task_auf_bot_schleife
 26657-26673  _telegram_befehlsmenue
  8651-8697   _telegram_polling_fehler
 26689-26724  _telegram_starten
  1611-1638   _telegram_ziele
 12139-12178  _test_proxy
 12561-12577  _testpush_resolve_live
 21007-21009  _text_schreiben
  9038-9049   _tg_abgelehnt_melden
  8235-8243   _tg_botname
  9031-9035   _tg_html_modus
  8193-8232   _tg_ki_dialog
 10230-10240  _tg_migriert_laden
 10226-10227  _tg_migriert_pfad
  8946-8967   _tg_sprache_setzen
  9999-10009  _tg_topics_load_into_mem
  9996-9997   _tg_topics_path
 10011-10018  _tg_topics_save
 19758-19786  _titel_setzen
 19789-19810  _titel_verteilen
 11423-11433  _token_ok
 10096-10112  _topic_anlegen
 10021-10028  _topic_forget
 13607-13618  _tracking_max_duration
  4991-5005   _tracking_remove_cleanup
  5022-5034   _tracking_resume_cleanup
  2024-2047   _try_attach_file_handler
 22977-22985  _tts_cleanup
 27580-27600  _tunnel_lage
 27741-27793  _tunnel_wacht_loop
 22478-22529  _twitch_channel_status
 25854-25908  _twitch_chat_loop
 24805-24818  _twitch_clip_versuchen
 25819-25835  _twitch_ereignis
 25695-25741  _twitch_eventsub_loop
 25802-25816  _twitch_kanal
 25838-25851  _twitch_lesen
 25790-25799  _twitch_zugang
 26495-26535  _update_lauf
 26478-26480  _update_neustart
  1574-1592   _upload_nach_neustart
  1742-1764   _upload_queue_abarbeiten
  1548-1572   _upload_queue_add
  1707-1715   _upload_queue_count
  1791-1835   _upload_queue_eintrag
  1518-1522   _upload_queue_load
  1838-1871   _upload_queue_nachher
  1508-1510   _upload_queue_path
  1692-1696   _upload_queue_remove
  1542-1546   _upload_queue_save
  1525-1540   _upload_queue_schreibbar
  1699-1705   _upload_queue_update
 10637-10672  _upload_rest_sichern
  1717-1739   _upload_window_loop
  8441-8448   _uptime_s
 13808-13817  _url_host
  3639-3737   _url_nachschlag
   947-951    _usage_record_claude
 28033-28055  _v37_pause_source
 27997-28007  _v37_restream_restart
 28010-28030  _v37_unpause_source
  8869-8913   _verbindung_verloren
  7270-7314   _viewer_sample_loop
  5294-5308   _volltext_ablegen
 11562-11565  _wants_html
  8451-8465   _warn_empty_env
 27387-27512  _watchdog_loop
 25298-25306  _wchat_thank_ok
 27708-27738  _werkzeug_wacht_loop
 20005-20043  _whisper_get_model
  8542-8550   _whisper_native_section
 19068-19074  _whisper_pool
 20169-20203  _whisper_segments
 20045-20061  _whisper_stumm
 20082-20166  _whisper_transcribe
 14298-14322  _write_restream_overlay
 14260-14295  _write_restream_overlay_async
 26067-26112  _youtube_api_chat_loop
 22532-22626  _youtube_api_status
 22629-22701  _youtube_channel_status
 26115-26269  _youtube_chat_loop
 24821-24846  _youtube_clip_versuchen
 25153-25166  _youtube_restream_autoconfig
 25169-25193  _youtube_restream_autoconfig_inner
 25263-25295  _youtube_send
 22769-22810  _youtube_set_channel
 25196-25230  _yt_access_token
 25022-25051  _yt_api_get
 25975-25997  _yt_api_nachricht
 25953-25972  _yt_bezahlt
 26003-26064  _yt_chat_lesen
 25233-25251  _yt_live_chat_id
 25935-25937  _yt_loeschen
 25911-25922  _yt_moderieren
 25943-25950  _yt_seit
 25259-25260  _yt_sendrate_cfg
 25925-25932  _yt_timeout
  3413-3414   _ytdlp_detect_available
  3429-3431   _ytdlp_einzeln
  3416-3427   _ytdlp_note_result
 13243-13245  _zombie_child_count
  7233-7267   _zuschauer_holen
 27214-27231  _zustand_kennzahlen
  8315-8339   about
  4904-4908   add_ai_log_entry
  5316-5413   add_recording
  4960-4983   add_tracking
  6815-6848   ai
  4469-4568   ai_chat
  4668-4678   ai_history_append
  4680-4685   ai_history_clear
  4657-4666   ai_history_load
  4642-4655   ai_rate_limit_check
  6877-6885   aireset
 19424-19452  azrael_chat
 26274-26377  brain_cmd
  3981-3986   build_recording_cmd
  4986-4989   bulk_add_trackings
  7582-7646   bulkadd
  9861-9979   check_all_trackings
  5037-5049   claim_live_transition
 18354-19000  class KickModerator
 15664-18105  class RestreamManager
  5209-5210   class _AufnahmeLockVerloren
  8805-8866   class _KickClusterSuche
 12449-12491  classify_proxy_anonymity
  6955-7015   cleanup
  5786-5792   cleanup_old_recordings
  5234-5241   clear_recording
 24849-24873  clip_moment
  7780-7856   cookies_cmd
  7859-7902   cookies_datei_cmd
  4951-4957   count_trackings_for_chat
  4889-4902   decide_preferred_recorder
  6311-6458   diag
 26538-26600  einnahmen_cmd
  4850-4866   finish_recording_attempt
  5010-5012   get_all_active_trackings
  5415-5418   get_all_recordings
  4828-4831   get_archive_entry
  2533-2538   get_cookie_health
  5485-5491   get_event_log
  4873-4887   get_last_recording_attempt
  3740-3782   get_live_status
  5496-5499   get_priority_poll_interval
  4868-4871   get_recent_recording_attempts
  5420-5423   get_recording_by_id
  4158-4187   get_redis
  5780-5784   get_storage_stats
  5535-5537   get_tiktok_status_distribution
  5051-5060   get_tracking_state
  5007-5008   get_trackings_for_group
 10786-11236  handle_recording_finished
 26649-26654  hilfe_cmd
  4736-4801   init_db
  6062-6100   live
  9117-9147   live_check_worker
  4242-4289   llm_chat
  4399-4440   llm_chat_sync
  4384-4396   llm_list_models
  5444-5477   log_event
  2150-2183   log_recording_failure
  8052-8109   logs_cmd
 28690-28957  main
  6851-6874   on_ai_media
  8186-8190   on_ai_reply
  8298-8312   on_azrael_mention
  8344-8376   on_callback
 10285-10303  on_chat_migration
  8252-8265   on_link_video
 19458-19564  oracle_handle
  7941-7944   pause_tracking
  5835-5840   profile_keyboard
  6015-6059   quelle
  8003-8049   quota
  9637-9711   reaper_loop
  5531-5533   record_tiktok_status
  6890-6920   recstatus
  4189-4197   redis_get_json
  4200-4206   redis_set_json
 26676-26686  report_cmd
 12494-12496  report_proxy_result
  2821-2863   resolve_tiktok_live_stream
  7947-7950   resume_tracking
 26727-26988  run_bot
 13095-13189  run_flask
  4911-4917   save_tiktok_check
  5213-5232   set_recording_file
  5015-5019   set_tracking_paused
 26634-26646  spenden_cmd
 10309-10320  split_and_send_video
  5925-5967   start
  4834-4848   start_recording_attempt
  7018-7056   stats
  5704-5757   stop_manual_recording
  7953-8000   stoprec
  7649-7679   suche_cmd
  7157-7165   summary_cmd
  8112-8183   sysres
  6460-6604   teststream
  5969-6010   tiktok
  7720-7777   topusers
  6148-6210   track
  6116-6145   track_exact
  6242-6309   tracklist
  5564-5702   trigger_manual_recording
  5139-5174   try_acquire_recording_lock
 26603-26631  unpause_cmd
  6212-6240   untrack
 26432-26475  update_cmd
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
ausspruch.py           anzeigename, configure, gesperrt, leck, pruefen, saubern, werbung, zeile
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
logschleuse.py         class Schleuse, eine_zeile, einreihen, entkoppeln, nachziehen, schwaerzen, stoppen, synchrone_handler, verloren, wartend, zuruecksetzen
looplag.py             bremser, erfassen, lage, spaeher_starten, stelle_aus_rahmen, takt, zuruecksetzen
loyalty.py             award_chat, award_return, configure, enabled, leaderboard, rank_for, status
mariadbrestore.py      benutzbar, class Abgebrochen, class Klient, ist_mariadb_dump, tabellen_im_dump, wiederherstellen
mariadbumzug.py        class UmzugAbgebrochen, env_setzen, geoeffnet_von, in_benutzung, quelle_zaehlen, umziehen, vergleichen, ziel_zaehlen
marketing.py           ai_flavor, class MarketingConfig, class MarketingState, compose, config, configure, default_targets, enabled, has_content, next_due_ts, post_discord, post_telegram, publish, should_post, state, state_save, variants
mcpdienste.py          class Abgelehnt, class BestandUnbekannt, class Unbekannt, export, lage, liste, llama_adresse, loeschen, speichern, testen, webui
meldedienst.py         discord_koerper, melden, senden, titel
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
