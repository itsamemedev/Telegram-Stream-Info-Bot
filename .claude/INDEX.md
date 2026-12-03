# NIGHTCRAWLER — Navigationskarte

Erzeugt von `python tools/ncpatch.py map`. Nach jeder Änderung an
Routen, Slash-Commands oder Top-Level-Funktionen neu erzeugen.
Zahlen sind Zeilennummern für `ncpatch show` / `ncpatch sym`.

## Flask-Routen in bot.py (34)

```
 11447  GET              /                                                dashboard
 12965  GET              /api/abo/status                                  api_abo_status
 12946  DELETE           /api/annotations/<int:aid>                       api_annotation_delete
 12064  GET              /api/automation/status                           api_automation_status
 12086  POST             /api/automation/toggle                           api_automation_toggle
 21852  GET              /api/channel/categories                          api_channel_categories
 21858  POST             /api/channel/set                                 api_channel_set
 21709  GET              /api/channels/status                             api_channels_status
 21411  GET/DELETE       /api/clip/<fn>                                   api_clip_file
 21394  GET              /api/clips                                       api_clips
 21440  POST/DELETE      /api/clips/clear                                 api_clips_clear
 21340  GET              /api/debug/threads                               api_debug_threads
 12951  GET              /api/events                                      api_events
 12442  GET              /api/events/stream                               api_events_stream
 12301  GET              /api/health                                      api_health
 21371  POST             /api/highlights/config                           api_highlights_config
 11377  POST             /api/login                                       dashboard_login_submit
 13183  GET/POST         /api/notifications/quiet-hours                   api_quiet_hours
 12371  GET              /api/notify/status                               api_notify_status
 12382  POST             /api/notify/test                                 api_notify_test
 13019  GET              /api/proxy/heatmap                               api_proxy_heatmap
 12996  GET              /api/proxy/trend                                 api_proxy_trend
 21458  GET              /api/tts/<fn>                                    api_tts_file
 22235  GET              /api/upload_window                               api_upload_window
 12544  GET              /archive/<int:eid>/download                      archive_download
 12570  GET              /download/<int:recording_id>                     download
 12503  GET              /health                                          health
 21212  GET              /healthz                                         healthz
 11368  GET              /login                                           dashboard_login_page
 11402  GET              /logout                                          dashboard_logout
 11409  GET              /manifest.webmanifest                            pwa_manifest
 22216  GET              /overlay                                         overlay_page
 11433  GET              /pwa-icon-<variant>.png                          pwa_icon
 11419  GET              /sw.js                                           pwa_service_worker
```

## Flask-Routen in Blueprints, nc/routes/ (361)

```
   195  GET              /api/active-recordings                           api_active_recordings   [nc/routes/auskunft.py]
   422  GET              /api/activity-pulse                              api_activity_pulse   [nc/routes/auskunft.py]
   195  GET              /api/ai-log                                      api_ai_log   [nc/routes/stats.py]
   165  GET              /api/ai-log/<int:entry_id>                       api_ai_log_detail   [nc/routes/stats.py]
  1074  GET              /api/ai/anomalies                                api_ai_anomalies   [nc/routes/ai.py]
   776  POST             /api/ai/ask                                      api_ai_ask   [nc/routes/ai.py]
   941  POST             /api/ai/claude/save                              api_claude_save   [nc/routes/ai.py]
   921  GET              /api/ai/claude/status                            api_claude_status   [nc/routes/ai.py]
   959  POST             /api/ai/claude/test                              api_claude_test   [nc/routes/ai.py]
   879  GET              /api/ai/config                                   api_ai_config   [nc/routes/ai.py]
   387  GET              /api/ai/conversations                            api_ai_conversations_list   [nc/routes/ai.py]
   398  POST             /api/ai/conversations                            api_ai_conversations_create   [nc/routes/ai.py]
   408  GET              /api/ai/conversations/<int:conv_id>              api_ai_conversation_get   [nc/routes/ai.py]
   431  DELETE           /api/ai/conversations/<int:conv_id>              api_ai_conversation_delete   [nc/routes/ai.py]
   438  PATCH            /api/ai/conversations/<int:conv_id>              api_ai_conversation_patch   [nc/routes/ai.py]
   449  POST             /api/ai/conversations/<int:conv_id>/messages     api_ai_conversation_send   [nc/routes/ai.py]
   582  POST             /api/ai/conversations/<int:conv_id>/stream       api_ai_conversation_stream   [nc/routes/ai.py]
   680  POST             /api/ai/diagnose                                 api_ai_diagnose   [nc/routes/ai.py]
  1315  GET              /api/ai/forecast-storage                         api_ai_forecast_storage   [nc/routes/ai.py]
  1347  GET              /api/ai/health-score/<username>                  api_ai_health_score   [nc/routes/ai.py]
   372  GET              /api/ai/models                                   api_ai_models   [nc/routes/ai.py]
  1027  GET              /api/ai/predict-golive/<username>                api_ai_predict_golive   [nc/routes/ai.py]
  1003  POST             /api/ai/query                                    api_ai_query   [nc/routes/ai.py]
  1180  GET              /api/ai/recommendations                          api_ai_recommendations   [nc/routes/ai.py]
  1228  GET              /api/ai/report                                   api_ai_report   [nc/routes/ai.py]
  1282  GET              /api/ai/retry-advice/<username>                  api_ai_retry_advice   [nc/routes/ai.py]
  1138  GET              /api/ai/segments                                 api_ai_segments   [nc/routes/ai.py]
   978  GET              /api/ai/skills                                   api_ai_skills   [nc/routes/ai.py]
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
    49  GET/POST         /api/audio/config                                api_audio_config   [nc/routes/audio.py]
    86  POST             /api/audio/testtone                              api_audio_testtone   [nc/routes/audio.py]
   238  GET/POST         /api/auto-archive-rules                          api_archive_rules   [nc/routes/wartung.py]
   263  DELETE           /api/auto-archive-rules/<int:rule_id>            api_archive_rule_delete   [nc/routes/wartung.py]
   268  POST             /api/auto-archive-rules/run                      api_archive_rules_run   [nc/routes/wartung.py]
   163  GET              /api/azrael/agents                               api_azrael_agents   [nc/routes/azrael.py]
    99  POST             /api/azrael/ask                                  api_azrael_ask   [nc/routes/azrael.py]
   223  GET/POST         /api/azrael/context                              api_azrael_context   [nc/routes/azrael.py]
   120  GET              /api/azrael/core                                 api_azrael_core   [nc/routes/azrael.py]
   343  POST             /api/azrael/live_pause                           api_azrael_live_pause   [nc/routes/azrael.py]
   329  GET              /api/azrael/live_status                          api_azrael_live_status   [nc/routes/azrael.py]
   351  POST             /api/azrael/live_test                            api_azrael_live_test   [nc/routes/azrael.py]
   174  GET              /api/azrael/memories                             api_azrael_memories   [nc/routes/azrael.py]
   419  POST             /api/azrael/persona                              api_azrael_persona_set   [nc/routes/azrael.py]
   410  GET              /api/azrael/personas                             api_azrael_personas   [nc/routes/azrael.py]
   315  GET              /api/azrael/piper_status                         api_azrael_piper_status   [nc/routes/azrael.py]
   190  POST             /api/azrael/react                                api_azrael_react   [nc/routes/azrael.py]
   232  GET              /api/azrael/reaction                             api_azrael_reaction   [nc/routes/azrael.py]
   244  GET              /api/azrael/reactions                            api_azrael_reactions   [nc/routes/azrael.py]
   374  GET              /api/azrael/transcript                           api_azrael_transcript   [nc/routes/azrael.py]
   282  POST             /api/azrael/tts_test                             api_azrael_tts_test   [nc/routes/azrael.py]
   268  GET              /api/azrael/voices                               api_azrael_voices   [nc/routes/azrael.py]
   381  GET/POST         /api/azrael/whisper_model                        api_azrael_whisper_model   [nc/routes/azrael.py]
   343  GET              /api/backoff-watch                               api_backoff_watch   [nc/routes/beobachtung.py]
   230  POST             /api/backup/run                                  api_backup_run   [nc/routes/wartung.py]
   196  GET              /api/backup/status                               api_backup_status   [nc/routes/wartung.py]
   179  POST             /api/backup/system                               api_backup_system   [nc/routes/wartung.py]
   399  GET              /api/bandwidth/live                              api_bandwidth_live   [nc/routes/auskunft.py]
   532  GET              /api/beobachtung/dienste                         api_beobachtung_dienste   [nc/routes/beobachtung.py]
   525  GET              /api/beobachtung/lage                            api_beobachtung_lage   [nc/routes/beobachtung.py]
   547  POST             /api/beobachtung/steuern                         api_beobachtung_steuern   [nc/routes/beobachtung.py]
   376  GET              /api/bookmarks                                   api_bookmarks_list   [nc/routes/auskunft.py]
   198  GET              /api/brain                                       api_brain   [nc/routes/brain.py]
   131  GET              /api/brain/alarms                                api_brain_alarms   [nc/routes/brain.py]
   116  GET              /api/brain/creator                               api_brain_creator   [nc/routes/brain.py]
    93  GET              /api/brain/graph                                 api_brain_graph   [nc/routes/brain.py]
   158  GET              /api/brain/growth                                api_brain_growth   [nc/routes/brain.py]
    80  GET              /api/brain/health                                api_brain_health   [nc/routes/brain.py]
    81  POST             /api/chat/send                                   api_chat_send   [nc/routes/chat.py]
    53  GET              /api/chat/send_status                            api_chat_send_status   [nc/routes/chat.py]
   174  GET              /api/checks                                      api_checks   [nc/routes/auskunft.py]
    39  GET              /api/cohost                                      api_cohost   [nc/routes/cohost.py]
    51  POST             /api/cohost/config                               api_cohost_config   [nc/routes/cohost.py]
    52  GET/POST         /api/collections                                 api_collections   [nc/routes/collections.py]
    87  POST/DELETE      /api/collections/<int:cid>                       api_collection_modify   [nc/routes/collections.py]
   122  GET              /api/collections/<int:cid>/trackings             api_collection_trackings   [nc/routes/collections.py]
   443  GET              /api/community/stats                             api_community_stats   [nc/routes/auskunft.py]
   556  POST             /api/config/restore                              api_config_restore   [nc/routes/settings.py]
   528  GET              /api/config/snapshot                             api_config_snapshot   [nc/routes/settings.py]
   253  GET              /api/cookies/age                                 api_cookies_age   [nc/routes/settings.py]
   188  POST             /api/cookies/bereinigen                          api_cookies_bereinigen   [nc/routes/settings.py]
   133  POST             /api/cookies/fetch                               api_cookies_fetch   [nc/routes/settings.py]
    74  GET              /api/cookies/health                              api_cookies_health   [nc/routes/settings.py]
    81  POST             /api/cookies/update                              api_cookies_update   [nc/routes/settings.py]
   496  GET              /api/data/export                                 api_data_export   [nc/routes/auskunft.py]
   274  GET              /api/db/export                                   api_db_export   [nc/routes/settings.py]
   301  POST             /api/db/import                                   api_db_import   [nc/routes/settings.py]
   399  POST             /api/db/restore/apply                            api_db_restore_apply   [nc/routes/settings.py]
   338  GET              /api/db/restore/list                             api_db_restore_list   [nc/routes/settings.py]
   356  POST             /api/db/restore/prepare                          api_db_restore_prepare   [nc/routes/settings.py]
   261  GET              /api/db/summary                                  api_db_summary   [nc/routes/settings.py]
   164  GET              /api/defense/attacks                             api_defense_attacks   [nc/routes/abwehr.py]
   125  GET              /api/defense/crowdsec                            api_defense_crowdsec   [nc/routes/abwehr.py]
   146  GET              /api/defense/fail2ban                            api_defense_fail2ban   [nc/routes/abwehr.py]
    91  GET              /api/defense/overview                            api_defense_overview   [nc/routes/abwehr.py]
   244  POST             /api/discord/announce                            api_discord_announce   [nc/routes/discord.py]
   170  GET              /api/discord/clips_week                          api_discord_clips_week   [nc/routes/discord.py]
   188  GET              /api/discord/community                           api_discord_community   [nc/routes/discord.py]
   160  GET              /api/discord/invite                              api_discord_invite   [nc/routes/discord.py]
    63  GET              /api/discord/overview                            api_discord_overview   [nc/routes/discord.py]
   136  POST             /api/discord/webhook_test                        api_discord_webhook_test   [nc/routes/discord.py]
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
    36  GET              /api/health-score                                api_health_score   [nc/routes/health.py]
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
   847  GET              /api/ki/wahl                                     api_ki_wahl   [nc/routes/ai.py]
   856  POST             /api/ki/wahl                                     api_ki_wahl_setzen   [nc/routes/ai.py]
   225  GET              /api/kick/channel                                api_kick_channel   [nc/routes/kick.py]
   247  POST             /api/kick/channel                                api_kick_channel_set   [nc/routes/kick.py]
   103  GET              /api/kick/oauth/callback                         api_kick_oauth_callback   [nc/routes/kick.py]
   174  POST             /api/kick/oauth/disconnect                       api_kick_oauth_disconnect   [nc/routes/kick.py]
   152  POST             /api/kick/oauth/redirect                         api_kick_oauth_redirect   [nc/routes/kick.py]
    85  GET              /api/kick/oauth/start                            api_kick_oauth_start   [nc/routes/kick.py]
   131  GET              /api/kick/oauth/status                           api_kick_oauth_status   [nc/routes/kick.py]
   181  GET/POST         /api/kick/sendcheck                              api_kick_sendcheck   [nc/routes/kick.py]
   119  POST             /api/kickmod/config                              api_kickmod_config   [nc/routes/kickmod.py]
   167  POST             /api/kickmod/import_badwords                     api_kickmod_import_badwords   [nc/routes/kickmod.py]
   184  GET              /api/kickmod/learned                             api_kickmod_learned   [nc/routes/kickmod.py]
   215  POST             /api/kickmod/learned/clear                       api_kickmod_learned_clear   [nc/routes/kickmod.py]
   191  POST             /api/kickmod/learned/promote                     api_kickmod_learned_promote   [nc/routes/kickmod.py]
   251  POST             /api/kickmod/say                                 api_kickmod_say   [nc/routes/kickmod.py]
   221  POST             /api/kickmod/start                               api_kickmod_start   [nc/routes/kickmod.py]
    82  GET              /api/kickmod/status                              api_kickmod_status   [nc/routes/kickmod.py]
   235  POST             /api/kickmod/stop                                api_kickmod_stop   [nc/routes/kickmod.py]
    66  GET              /api/lagebild                                    api_lagebild   [nc/routes/lagebild.py]
   173  GET              /api/leitstand                                   api_leitstand   [nc/routes/leitstand.py]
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
   257  GET              /api/ops/audit                                   api_ops_audit   [nc/routes/ops.py]
   324  GET              /api/ops/db-stats                                api_ops_db_stats   [nc/routes/ops.py]
   352  GET              /api/ops/disk-breakdown                          api_ops_disk_breakdown   [nc/routes/ops.py]
   203  GET              /api/ops/errors                                  api_ops_errors   [nc/routes/ops.py]
   270  GET              /api/ops/healthcheck                             api_ops_healthcheck   [nc/routes/ops.py]
   505  GET              /api/ops/log-tail                                api_ops_log_tail   [nc/routes/ops.py]
    80  GET              /api/ops/logtail                                 api_ops_logtail   [nc/routes/ops.py]
   168  GET              /api/ops/metrics                                 api_ops_metrics   [nc/routes/ops.py]
   151  GET              /api/ops/resource_history                        api_ops_resource_history   [nc/routes/ops.py]
   391  GET              /api/ops/version                                 api_ops_version   [nc/routes/ops.py]
   238  GET              /api/outcomes                                    api_outcomes   [nc/routes/auskunft.py]
   326  POST             /api/overlay/config                              api_overlay_config   [nc/routes/overlay.py]
   293  POST             /api/overlay/event                               api_overlay_event   [nc/routes/overlay.py]
   171  GET              /api/overlay/state                               api_overlay_state   [nc/routes/overlay.py]
   268  GET              /api/profile/<username>                          api_profile   [nc/routes/beobachtung.py]
   590  POST             /api/profile/lookup-bulk                         api_profile_lookup_bulk   [nc/routes/beobachtung.py]
   565  GET              /api/profile/snapshots/<username>                api_profile_snapshots   [nc/routes/beobachtung.py]
   308  GET              /api/public/stats                                api_public_stats   [nc/routes/auskunft.py]
   144  GET              /api/pulse                                       api_pulse   [nc/routes/auskunft.py]
   992  GET              /api/rec/classify/<int:rec_id>                   api_rec_classify   [nc/routes/recordings.py]
  1133  GET              /api/rec/compress-candidates                     api_rec_compress_candidates   [nc/routes/recordings.py]
  1161  GET              /api/rec/orphans                                 api_rec_orphans   [nc/routes/recordings.py]
  1181  POST             /api/rec/orphans/clean                           api_rec_orphans_clean   [nc/routes/recordings.py]
   979  GET              /api/rec/quality/<int:rec_id>                    api_rec_quality   [nc/routes/recordings.py]
  1041  POST             /api/rec/retention/apply                         api_rec_retention_apply   [nc/routes/recordings.py]
  1028  POST             /api/rec/retention/preview                       api_rec_retention_preview   [nc/routes/recordings.py]
  1009  GET              /api/rec/timeline/<username>                     api_rec_timeline   [nc/routes/recordings.py]
   347  GET              /api/recording-attempts                          api_recording_attempts   [nc/routes/auskunft.py]
   647  GET/POST         /api/recordings/<int:rid>/annotations            api_recording_annotations   [nc/routes/recordings.py]
   642  POST             /api/recordings/<int:rid>/bookmark               api_recording_bookmark   [nc/routes/recordings.py]
   690  POST             /api/recordings/<int:rid>/fingerprint            api_recording_fingerprint   [nc/routes/recordings.py]
   573  GET              /api/recordings/<int:rid>/inspect                api_recording_inspect   [nc/routes/recordings.py]
   907  POST             /api/recordings/<int:rid>/label                  api_recording_label   [nc/routes/recordings.py]
   664  GET              /api/recordings/<int:rid>/manifest               api_recording_manifest   [nc/routes/recordings.py]
   627  GET/POST/DELETE  /api/recordings/<int:rid>/notes                  api_recording_notes   [nc/routes/recordings.py]
   600  GET              /api/recordings/<int:rid>/quality                api_recording_quality   [nc/routes/recordings.py]
   881  POST             /api/recordings/<int:rid>/rating                 api_recording_rating   [nc/routes/recordings.py]
   744  POST             /api/recordings/<int:rid>/restore                api_recording_restore   [nc/routes/recordings.py]
   840  POST             /api/recordings/<int:rid>/star                   api_recording_star   [nc/routes/recordings.py]
   739  POST             /api/recordings/<int:rid>/trash                  api_recording_trash   [nc/routes/recordings.py]
   672  GET              /api/recordings/<int:rid>/waveform               api_recording_waveform   [nc/routes/recordings.py]
   463  POST             /api/recordings/<int:tracking_id>/stop           api_recording_stop   [nc/routes/recordings.py]
   924  GET              /api/recordings/by-label/<label>                 api_recordings_by_label   [nc/routes/recordings.py]
   551  GET              /api/recordings/daily                            api_recordings_daily   [nc/routes/recordings.py]
   802  POST             /api/recordings/dedup-scan                       api_dedup_scan   [nc/routes/recordings.py]
   957  GET              /api/recordings/disconnects                      api_recording_disconnects   [nc/routes/recordings.py]
   942  GET              /api/recordings/labels                           api_recordings_labels   [nc/routes/recordings.py]
   507  GET              /api/recordings/list                             api_recordings_list   [nc/routes/recordings.py]
   734  POST             /api/recordings/manual/<int:mid>/stop            api_manual_stop   [nc/routes/recordings.py]
   720  GET              /api/recordings/manual/list                      api_manual_list   [nc/routes/recordings.py]
   703  POST             /api/recordings/manual/start                     api_manual_start   [nc/routes/recordings.py]
   760  GET              /api/recordings/overview                         api_recordings_overview   [nc/routes/recordings.py]
  1324  GET              /api/recordings/session/<sid>                    api_recording_session   [nc/routes/recordings.py]
  1478  POST             /api/recordings/session/<sid>/join               api_recording_session_join   [nc/routes/recordings.py]
  1288  GET              /api/recordings/sessions                         api_recording_sessions   [nc/routes/recordings.py]
   860  GET              /api/recordings/starred                          api_recordings_starred   [nc/routes/recordings.py]
   749  GET              /api/recordings/trash                            api_trash_list   [nc/routes/recordings.py]
   510  POST             /api/restream/<int:rid>/delete                   api_restream_delete   [nc/routes/restream.py]
   488  POST             /api/restream/<int:rid>/edit                     api_restream_edit   [nc/routes/restream.py]
   554  POST             /api/restream/<int:rid>/start                    api_restream_start   [nc/routes/restream.py]
   571  POST             /api/restream/<int:rid>/stop                     api_restream_stop   [nc/routes/restream.py]
   623  GET              /api/restream/chatfeed                           api_restream_chatfeed   [nc/routes/restream.py]
   460  POST             /api/restream/create                             api_restream_create   [nc/routes/restream.py]
   275  GET              /api/restream/deck                               api_restream_deck   [nc/routes/restream.py]
   168  GET              /api/restream/health                             api_restream_health   [nc/routes/restream.py]
   645  POST             /api/restream/layout                             api_restream_layout   [nc/routes/restream.py]
   423  GET              /api/restream/list                               api_restream_list   [nc/routes/restream.py]
   691  GET              /api/restream/pausenbild                         api_restream_pausenbild   [nc/routes/restream.py]
   711  POST             /api/restream/pausenbild                         api_restream_pausenbild_hochladen   [nc/routes/restream.py]
   737  DELETE           /api/restream/pausenbild                         api_restream_pausenbild_zuruecksetzen   [nc/routes/restream.py]
   698  GET              /api/restream/pausenbild/bild                    api_restream_pausenbild_bild   [nc/routes/restream.py]
   137  POST             /api/restream/report                             api_restream_report   [nc/routes/restream.py]
   584  POST             /api/restream/start_all                          api_restream_start_all   [nc/routes/restream.py]
   610  POST             /api/restream/stop_all                           api_restream_stop_all   [nc/routes/restream.py]
   201  GET              /api/restream/testpush                           api_testpush_status   [nc/routes/restream.py]
   226  POST             /api/restream/testpush                           api_testpush_run   [nc/routes/restream.py]
   398  GET              /api/restream/verify                             api_restream_verify   [nc/routes/restream.py]
   148  GET              /api/retention/preview                           api_retention_preview   [nc/routes/wartung.py]
   160  POST             /api/retention/run                               api_retention_run   [nc/routes/wartung.py]
   614  POST             /api/schedule/add                                api_schedule_add   [nc/routes/settings.py]
   604  GET              /api/schedule/list                               api_schedule_list   [nc/routes/settings.py]
   644  POST             /api/schedule/remove                             api_schedule_remove   [nc/routes/settings.py]
    65  POST             /api/scheduler/add                               api_scheduler_add   [nc/routes/scheduler.py]
    86  POST             /api/scheduler/delete                            api_scheduler_delete   [nc/routes/scheduler.py]
    52  GET              /api/scheduler/list                              api_scheduler_list   [nc/routes/scheduler.py]
   102  POST             /api/scheduler/toggle                            api_scheduler_toggle   [nc/routes/scheduler.py]
   366  GET              /api/search                                      api_search   [nc/routes/auskunft.py]
    94  GET              /api/selftest                                    api_selftest   [nc/routes/selbsttest.py]
   456  GET              /api/shield/stats                                api_shield_stats   [nc/routes/auskunft.py]
   128  GET              /api/stats                                       api_stats   [nc/routes/stats.py]
   219  GET              /api/stats/failures-by-pattern                   api_failures_by_pattern   [nc/routes/stats.py]
   214  GET              /api/stats/tiktok-status                         api_tiktok_status   [nc/routes/stats.py]
   274  GET              /api/stats/timeline                              api_stats_timeline   [nc/routes/stats.py]
   110  GET              /api/storage                                     api_storage   [nc/routes/wartung.py]
   116  POST             /api/storage/cleanup                             api_storage_cleanup   [nc/routes/wartung.py]
   578  GET              /api/stream/inspect/<username>                   api_stream_inspect   [nc/routes/beobachtung.py]
   397  GET              /api/stream/timeline                             api_stream_timeline   [nc/routes/beobachtung.py]
   427  GET              /api/stream/transcript                           api_stream_transcript   [nc/routes/beobachtung.py]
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
    74  GET              /api/system                                      api_system   [nc/routes/systemlage.py]
   116  GET              /api/system-resources                            api_system_resources   [nc/routes/health.py]
   178  GET              /api/system/check_timing                         api_check_timing   [nc/routes/systemlage.py]
   118  GET              /api/system/config_drift                         api_config_drift   [nc/routes/systemlage.py]
   141  GET              /api/system/config_snapshot                      api_system_config_snapshot   [nc/routes/systemlage.py]
   238  GET              /api/system/preflight                            api_system_preflight   [nc/routes/systemlage.py]
   105  GET              /api/system/preflight_history                    api_system_preflight_history   [nc/routes/systemlage.py]
   375  GET              /api/system/resilience                           api_system_resilience   [nc/routes/systemlage.py]
   389  GET              /api/tags                                        api_tags_list   [nc/routes/auskunft.py]
   189  GET              /api/top                                         api_top   [nc/routes/auskunft.py]
   239  GET              /api/trackings                                   api_trackings   [nc/routes/trackings.py]
   460  POST             /api/trackings/<int:tid>/collection              api_tracking_collection   [nc/routes/trackings.py]
   489  POST             /api/trackings/<int:tid>/max-duration            api_tracking_max_duration   [nc/routes/trackings.py]
   409  GET/POST         /api/trackings/<int:tid>/priority                api_tracking_priority   [nc/routes/trackings.py]
   422  POST             /api/trackings/<int:tid>/quick-restart           api_tracking_quick_restart   [nc/routes/trackings.py]
   518  GET              /api/trackings/<int:tid>/settings                api_tracking_settings   [nc/routes/trackings.py]
   395  GET/POST/DELETE  /api/trackings/<int:tid>/tags                    api_tracking_tags   [nc/routes/trackings.py]
   270  POST             /api/trackings/<int:tracking_id>/notes           api_tracking_notes   [nc/routes/trackings.py]
   315  POST             /api/trackings/<int:tracking_id>/pause           api_tracking_pause   [nc/routes/trackings.py]
   339  POST             /api/trackings/<int:tracking_id>/recheck         api_tracking_recheck   [nc/routes/trackings.py]
   326  POST             /api/trackings/<int:tracking_id>/resume          api_tracking_resume   [nc/routes/trackings.py]
   166  POST             /api/trackings/bulk                              api_trackings_bulk   [nc/routes/trackings.py]
   284  GET              /api/trackings/export                            api_trackings_export   [nc/routes/trackings.py]
   135  GET              /api/trackings/groups                            api_trackings_groups   [nc/routes/trackings.py]
   376  GET              /api/trackings/tags-map                          api_trackings_tags_map   [nc/routes/trackings.py]
   431  GET              /api/trackings/watchlist-export                  api_watchlist_export   [nc/routes/trackings.py]
   265  GET              /api/trend-7d                                    api_trend_7d   [nc/routes/auskunft.py]
   121  POST             /api/tunnel/set                                  api_tunnel_set   [nc/routes/ops.py]
   100  GET              /api/tunnel/status                               api_tunnel_status   [nc/routes/ops.py]
   132  POST             /api/tunnel/test                                 api_tunnel_test   [nc/routes/ops.py]
   113  POST             /api/tunnel/toggle                               api_tunnel_toggle   [nc/routes/ops.py]
   125  GET              /api/twitch/oauth/callback                       api_twitch_oauth_callback   [nc/routes/twitch.py]
    77  POST             /api/twitch/oauth/redirect                       api_twitch_oauth_redirect   [nc/routes/twitch.py]
   101  GET              /api/twitch/oauth/start                          api_twitch_oauth_start   [nc/routes/twitch.py]
    55  GET              /api/twitch/oauth/status                         api_twitch_oauth_status   [nc/routes/twitch.py]
   453  GET              /api/update/backups                              api_update_backups   [nc/routes/ops.py]
   419  GET              /api/update/check                                api_update_check   [nc/routes/ops.py]
   478  POST             /api/update/restart                              api_update_restart   [nc/routes/ops.py]
   458  POST             /api/update/rollback                             api_update_rollback   [nc/routes/ops.py]
   441  POST             /api/update/start                                api_update_start   [nc/routes/ops.py]
   434  GET              /api/update/status                               api_update_status   [nc/routes/ops.py]
   251  GET              /api/userstats                                   api_userstats   [nc/routes/auskunft.py]
   317  GET              /api/version                                     api_version   [nc/routes/auskunft.py]
    52  GET/POST         /api/webhooks                                    api_webhooks   [nc/routes/webhooks.py]
    92  DELETE           /api/webhooks/<int:wid>                          api_webhook_delete   [nc/routes/webhooks.py]
   123  POST             /api/webhooks/<int:wid>/test                     api_webhook_test   [nc/routes/webhooks.py]
   107  POST             /api/webhooks/<int:wid>/toggle                   api_webhook_toggle   [nc/routes/webhooks.py]
   131  GET              /api/youtube/oauth/callback                      api_youtube_oauth_callback   [nc/routes/youtube.py]
   152  POST             /api/youtube/oauth/forget                        api_youtube_oauth_forget   [nc/routes/youtube.py]
   164  POST             /api/youtube/oauth/logout                        api_youtube_oauth_logout   [nc/routes/youtube.py]
    89  POST             /api/youtube/oauth/redirect                      api_youtube_oauth_redirect   [nc/routes/youtube.py]
   113  GET              /api/youtube/oauth/start                         api_youtube_oauth_start   [nc/routes/youtube.py]
    67  GET              /api/youtube/oauth/status                        api_youtube_oauth_status   [nc/routes/youtube.py]
   199  GET              /api/youtube/sendrate                            api_youtube_sendrate   [nc/routes/youtube.py]
    73  GET              /fonts/<name>                                    schrift   [nc/routes/schriften.py]
    66  GET              /fonts/schriften.css                             schriften_css   [nc/routes/schriften.py]
   469  GET              /metrics                                         api_prometheus_metrics   [nc/routes/beobachtung.py]
   133  GET              /overlay/chat                                    overlay_chatbild   [nc/routes/overlay.py]
   148  GET              /overlay/chat.json                               overlay_chatbild_daten   [nc/routes/overlay.py]
```

## Discord-Slash-Commands in discordbot.py (67)

```
  2728  /about                  Ueber diesen Bot
  1269  /ai                     
  2728  /aireset                KI-Kontext zuruecksetzen
  1714  /ask                    
  1370  /assign_role            
  1428  /ban                    
  2684  /botstats               
  2728  /brain                  Brain-Lage: Regeln, Agenten, Empfehlungen
  2728  /bulkadd                Mehrere User auf einmal tracken · a b c
  2728  /cleanup                Alte Aufnahmen aufraeumen
  1987  /clearwarns             
  2648  /clip                   
  2633  /clipoftheweek          
  1850  /clips                  
  2728  /cookies                Cookie-Status — mit 'holen' selbst beziehen · [holen]
  1325  /create_category        
  1296  /create_channel         
  1360  /create_group           
  1335  /create_role            
  1311  /create_voice           
  1591  /daily                  
  2728  /diag                   Vollstaendige Diagnose
  2728  /einnahmen              Einnahmen und Spenden
  1743  /event                  
  1785  /events                 
  1890  /follow                 
  1879  /help                   
  1416  /kick                   
  1563  /leaderboard            
  2728  /live                   Live-Status sofort pruefen · @user
  1837  /livenow                
  2728  /logs                   Letzte Fehler aus dem Log
  2728  /pause                  Tracking pausieren · @user
  1865  /post_test              
  1675  /profile                
  1454  /purge                  
  2728  /quelle                 Stream-Quellen eines Live-Nutzers messen (alle Wege, ffprobe
  2728  /quota                  Speicher-Quota
  1550  /rank                   
  1825  /recstatus              
  1382  /remove_role            
  2728  /report                 Azrael-Sentinel-Wochenreport
  1282  /restream_status        
  2728  /resume                 Tracking fortsetzen · @user
  1394  /set_channel_perms      
  1514  /setup_community        
  1531  /setup_targets          
  1811  /spenden                
  1924  /stats                  
  1241  /status                 
  2728  /stoprec                Laufende Aufnahme sauber beenden · @user
  2025  /streaminfo             
  2728  /summary                Tageszusammenfassung
  2728  /sysres                 System-Ressourcen
  2728  /teststream             Recorder-Selbsttest · @user
  2728  /tiktok                 Profil-Analyse eines TikTok-Accounts · ‹name›
  1440  /timeout                
  1997  /topstreamers           
  2728  /topusers               Top-Streamer nach Aufnahmen
  1150  /track                  
  2728  /track_exact            Exakten Usernamen tracken (ohne Korrektur) · ‹name›
  1254  /tracklist              
  1906  /unfollow               
  2728  /unpause                Auto-pausierte Quelle wieder aktivieren · @user
  1203  /untrack                
  1945  /warn                   
  1973  /warnings               
```

## Discord-Events in discordbot.py (4)

```
  2832  on_member_join
  2789  on_message
  2749  on_raw_reaction_add
  2869  on_ready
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
  2132-2183   _award_xp
  1468-1484   _bereiche_bericht
   557-568    _clip_kopieren
  2348-2377   _clip_week_leader
  2401-2412   _clipoftheweek_loop
   668-721    _clips_einsortieren
  2988-3052   _community_events_loop
   359-368    _dc_abbruch_melden
  2102-2108   _dc_bereit
  2059-2081   _dc_client
   342-356    _dc_fehlerart
  2084-2093   _dc_offen
  2111-2123   _dc_warten
  3092-3127   _disc_automod_check
   475-480    _disc_sprache_setzen
  2186-2234   _discord_ai_automod
   893-935    _discord_automod
  2237-2257   _discord_azrael_reply
  2552-2945   _discord_run_once
   249-326    _discord_start
   371-425    _ensure_discord_invite
  2951-2985   _ensure_error_channel
   504-517    _ensure_rank_roles
  1113-1127   _ensure_team_roles
  3055-3085   _error_channel_loop
   952-966    _follow_erlaubt
   611-615    _getrackte_nutzer
   945-949    _guard
   826-890    _handle_voice_ai
   483-501    _is_admin
   583-608    _link_video
  2302-2310   _liveboard_loop
   969-971    _name_ungueltig
  1007-1041   _on_level_up
   749-750    _par_chat_id
  2380-2398   _post_clip_of_week
  2313-2331   _post_weekly_digest
   520-546    _provision_base_channels
   984-1004   _rang_pruefen
   974-981    _rang_satz
  1817-1913   _reg_betrieb
  1487-1580   _reg_community_setup
  1583-1664   _reg_daily_profil
  1707-1804   _reg_frage_events
  1228-1284   _reg_info
  1408-1465   _reg_moderation
  1667-1704   _reg_profil
  1351-1405   _reg_rollen
  1287-1348   _reg_server
  1807-1814   _reg_spenden
  1916-2008   _reg_streamer
  2011-2056   _reg_system
  1141-1225   _reg_tracking
  1076-1110   _run_tg_handler
   812-823    _shim_chat_id
  2510-2539   _stern_an_telegram
  2542-2549   _stern_anspruch_zurueck
  2415-2507   _stern_highlight
   166-228    _uebernehmen
   571-580    _umzugsmarken
  2266-2299   _update_liveboard
   798-809    _voice_dauer
   769-776    _voice_max_s
   779-795    _voice_zulassen
  2334-2345   _weekly_digest_loop
   549-554    _ziel_guild
   618-665    _ziele_abgleichen
   730-746    _ziele_sync_loop
   724-727    _ziele_takt_min
   231-234    starte
```

## Top-Level-Symbole in bot.py (598 Funktionen, 4 Klassen)

```
 27161-27183  _abbruch_datenbank_unlesbar
  2927-2928   _abo_key
  2948-2966   _abo_probe_dump
 27283-27299  _abschied_wachen
 27302-27320  _abschluss
 17327-17334  _ad_allowlist
 18514-18520  _agent_for
 18523-18539  _ai_telemetry
 19091-19109  _alert
 22656-22706  _alert_monitor_loop
 19796-19853  _alte_beilagen_einsammeln
 23093-23155  _announce_loop
  3879-3889   _anthropic_key
  3892-3894   _anthropic_model
 10900-10903  _arg_int
  2919-2924   _as_dict
 26847-26856  _async_exc_handler
 19280-19302  _audio_tap_cmd
 20360-20419  _audio_tap_melden
 19316-19340  _audio_tap_sammler
 23428-23477  _aufnahme_an_server
 10245-10282  _aufnahme_beim_stopp_sichern
 19738-19759  _aufnahme_chat_ausklang
 19722-19735  _aufnahme_chat_beginnen
 19881-19902  _aufnahme_chat_dienst
 20101-20173  _aufnahme_chat_einarbeiten
 19717-19719  _aufnahme_chat_modus
 19905-19954  _aufnahme_chat_nachtrag
 19762-19793  _aufnahme_chat_vormerken
 19872-19878  _aufnahme_chat_wecken
 25963-25965  _aufnahme_deckel
 19957-19978  _aufnahme_fertigmachen
 23342-23411  _aufnahme_nach_discord
 10285-10303  _aufnahme_platz_frei
 10170-10215  _aufnahme_verteilen
 27247-27267  _aufnahmen_abschliessen
 27186-27244  _aufraeumen
 11189-11258  _auth_cookie
 11143-11185  _auth_guard
  2147-2152   _auto_on
 21075-21101  _auto_restream_loop
 14450-14492  _avatar_frames_laden
 17377-17390  _azrael_brain_kontext
 24394-24409  _azrael_broadcast_reply
 24291-24316  _azrael_chat_reply
 24263-24288  _azrael_chat_should_reply
 24322-24324  _azrael_gate_cfg
  4423-4438   _azrael_ki
 18542-18556  _azrael_live_state
  4441-4464   _azrael_lokal
 22102-22116  _azrael_overlay_state
 18598-18606  _azrael_persona_kern
 18973-19027  _azrael_proactive_loop
 18362-18418  _azrael_reaction_to_chats
 24327-24334  _azrael_reply_all_chats
  4467-4482   _azrael_schweigt_melden
 24250-24260  _azrael_self_names
 24362-24391  _azrael_send_to
 14411-14447  _azrael_spricht
 14776-14789  _azrael_stimme_stumm
 18562-18595  _azrael_system
 22790-22793  _backup_active
 22871-22884  _backup_loop
  5681-5704   _betreiber_pruefen
 26052-26056  _betrieb
 26920-26929  _brain_crowdsec_snap
 27088-27091  _brain_db_health
 25254-25294  _brain_fragen
 22577-22586  _brain_growth_loop
 11576-11603  _brain_growth_snapshot
  2838-2872   _brain_hint_delay
 26992-27027  _brain_moderation_snap
  7001-7029   _brain_notify
 27094-27116  _brain_recording_snap
 26932-26989  _brain_restream_health
 27119-27132  _brain_tiktok_status_snap
 12417-12438  _browser_push
 14856-14860  _build_restream_cmd
  5707-5734   _can_stop_tracking
  2258-2280   _capture_set_cookies
 13049-13052  _cfg_get
 13055-13057  _cfg_set
 21813-21848  _channel_set_all
 13492-13495  _chat_connected
 13498-13514  _chat_disconnected
 19866-19869  _chat_einarbeiten_async
  9661-9691   _chat_is_forum
 19686-19711  _chat_listener_abbauen
  9833-9868   _chat_migriert
  9871-9872   _chat_migriert_async
 13528-13530  _chat_sanitize
 13477-13489  _chat_stat
  4297-4309   _check_ai_models_sync
 11771-11814  _classify_pool_anonymity
   924-946    _claude_chat_sync_metered
 10945-10951  _client_ip
 23892-23906  _clip_chat_ass
 23239-23285  _clip_prune
 23288-23298  _clip_recfile_for
 23805-23880  _clip_schneiden
 23909-23915  _clip_should_velocity
 23480-23566  _clip_to_discord
 20062-20067  _clips_abwarten
  4079-4088   _close_ai_session
 24440-24455  _cohost_broadcast
 24425-24426  _cohost_cfg
 24482-24494  _cohost_fire_highlight
 24429-24437  _cohost_gate
 24458-24479  _cohost_highlight
  7343-7404   _cookie_alarm_loop
  2348-2349   _cookie_autofetch_info
  2332-2336   _cookie_autorefresh_info
 26517-26539  _cookie_bezug_loop
 26542-26567  _cookie_bezug_runde
  2235-2239   _cookie_header
 10954-10959  _cookie_sicher
  2361-2375   _cookies_selbst_holen
  4572-4574   _create_index_safe
  7229-7256   _daily_summary_loop
  3405-3430   _darf_ytdlp_nachschlagen
 12585-12606  _dashboard_adresse
 10974-10978  _dashboard_hostnamen
  1544-1574   _dashboard_trackings_umziehen
 23883-23889  _datei_weg
 22630-22653  _db_maintenance_loop
  7179-7226   _db_vacuum_loop
 12609-12618  _deck_intern_url
 17350-17374  _detect_foreign_ad
  1825-1836   _diag_path_owner
 18842-18887  _director_finalize
 20350-20357  _director_for
 18791-18839  _director_mark
 23718-23721  _disc_state_get
 23724-23731  _disc_state_set
 23414-23425  _discord_aufnahme_gilden
 22558-22567  _discord_bot_starten
 22521-22532  _discord_einladung_merken
 22570-22574  _discord_invite
 22535-22555  _discord_kontext
 23679-23715  _discord_live_thread
 19030-19042  _discord_notify
 22493-22518  _discord_ops_alert
 23577-23675  _discord_post_user
 23158-23164  _discord_stop
  7259-7340   _disk_alarm_loop
 26388-26439  _disk_autoclean
 26703-26716  _disk_guard_loop
 14390-14397  _drossel_hoeher
 14386-14387  _drossel_stufe
 14400-14408  _drossel_zuruecksetzen
 12787-12789  _dump_all_threads
 26059-26073  _einstellungen_startzeile
  2407-2488   _ensure_cookie_file_netscape
  9762-9765   _ensure_notify_topic
 11921-11958  _ensure_proxy_ready
  9701-9724   _ensure_topic
   767-769    _env_int
   772-774    _env_int_range
 19075-19088  _event_webhook
 13275-13288  _evolution_loop
  6407-6441   _extract_file_payload
  1526-1541   _fanout_ziele
 27323-27388  _fatal_vom_botteil
 25968-25983  _fd_grenze_anheben
  5249-5259   _fehler_text
 11670-11688  _fetch_proxy_list
 19655-19683  _fetch_tiktok_room_id
   852-855    _ff_cmd
 20075-20098  _ffprobe_masse
 14314-14330  _fifo_schreiber_wecken
 14102-14107  _find_chromium
  3800-3802   _find_external_recorder
  2551-2553   _find_stream_urls
 13098-13123  _fire_webhooks
  8292-8302   _fork_safe
   957-970    _freeai_chat_sync_metered
  4067-4076   _get_ai_session
  8120-8160   _get_live_info
  3248-3255   _get_resolve_semaphore
  8833-9268   _handle_single_tracking
 26172-26174  _hb
 26177-26194  _hb_while
 21325-21336  _healthz_fuer_aufrufer
 26218-26246  _heap_zurueckgeben
 11262-11279  _herkunft_guard
 13542-13544  _highlight_cfg
 13547-13576  _highlight_observe
 12621-12631  _htmlov_basis_url
 14174-14182  _htmlov_bild_schreiben
 14143-14171  _htmlov_dauerbrowser
 14122-14140  _htmlov_screenshot_cmd
 14110-14119  _htmlov_url
 19342-19352  _httpx_proxy
 13131-13143  _in_quiet_hours
 27147-27158  _init_db_oder_abbruch
 28002-28033  _install_fast_eventloop
 10795-10849  _install_fast_json
 12792-12808  _install_faulthandler
 21121-21130  _intel_ensure_schema
 21173-21208  _intel_index_loop
 21142-21157  _intel_index_one
 21133-21139  _intel_semantic
  5659-5679   _is_authorized
  8659-8680   _is_dead
  2047-2054   _is_process_running
  7031-7038   _is_quiet_hours
  1415-1424   _is_upload_window
  5081-5096   _iso
 10962-10971  _ist_lokal
 10884-10897  _json_error_handler
  4141-4160   _ki_nach_deckwahl
  4218-4227   _ki_rueckfall_melden
  8534-8541   _kick_cluster_gefunden
  8469-8531   _kick_cluster_weiter
  7080-7122   _kick_follower_count
  7064-7067   _kick_slug
  8439-8466   _kick_ws_pause
 27135-27144  _kickmod_boot
 26483-26486  _lagebild_discord_aufnahme
 26496-26500  _lagebild_kick_chat
 26489-26493  _lagebild_overlay
 26503-26505  _lagebild_spendenziel
 26470-26480  _lagebild_upload
 13160-13162  _latest_popularity
  1981-1990   _laufstand
 26658-26700  _laufstand_loop
 26096-26134  _leistung_erheben
  8009-8036   _link_video_senden
  8820-8831   _live_check_frist_melden
  2982-2995   _live_ohne_stream
 20758-20807  _live_react_loop
 20422-20744  _live_react_worker
  3648-3762   _live_status_aufloesen
 18421-18432  _live_transcript_push
 20746-20756  _live_users
 18890-18970  _living_title_loop
 22796-22868  _local_backup_scan
  5015-5044   _lock_update
 10866-10880  _log_5xx
 26137-26169  _log_schleuse_pruefen
   842-849    _log_sicher
 14868-14880  _looks_like_codec_err
 14863-14865  _looks_like_source_expired
  8378-8387   _loop_erholt
  8344-8375   _loop_fehler
 12811-12820  _loop_heartbeat
 25874-25907  _loop_lag_monitor
 25921-25941  _loop_stockung_melden
 25944-25954  _loop_takt_starten
 12823-12896  _loop_watchdog_thread
 18298-18315  _loyalty_add
 18289-18295  _loyalty_get
 18318-18326  _loyalty_top
  5360-5379   _manual_status
  8682-8683   _mark_dead
 12141-12157  _marketing_loop
 24341-24359  _maybe_handle_command
 26802-26826  _maybe_hype_clip
 23208-23236  _meme_klassifizieren
 20008-20059  _meme_schneiden
 19981-20005  _meme_zusammenschnitt
  4559-4564   _migrate_columns
 24624-24635  _mod_is_exempt
 24638-24643  _mod_warn_first
 24646-24649  _mod_warn_text
 13317-13336  _modlog
 13300-13314  _modlog_schreiben
  1108-1110   _multistream_targets
  3433-3469   _nachschlag_ytdlp
  8305-8306   _nc_create_subprocess_exec
  8309-8310   _nc_create_subprocess_shell
 12255-12272  _news_loop
 13359-13361  _normalize_ingest
  2769-2786   _note_check_duration
  9756-9759   _notify_topic_name
  4163-4168   _nur_free
  4171-4175   _nur_free_sync
  4178-4215   _nur_lokal_sync
  2973-2979   _offline_ergebnis
  3472-3495   _ohne_url_melden
 18447-18455  _oracle_memories
 18742-18776  _oracle_memorize
 18458-18471  _oracle_persona
 18440-18444  _oracle_recent_text
 13765-13766  _ov_atomic_write
 13756-13758  _ov_bar
 17255-17267  _ov_clip_text
 13761-13762  _ov_oneline
 13855-13916  _overlay_kanalweit
 22151-22209  _overlay_push
 14056-14099  _overlay_render_size
 13919-13946  _overlay_sendebild_schreiben
 13428-13432  _overlay_session_reset
 22118-22120  _overlay_src_ok
 13775-13787  _overlay_takt
 17337-17347  _own_invites
 14051-14053  _parse_size
 14841-14850  _pause_avatar_feeder
  7654-7687   _pause_resume_cmd
  2286-2330   _persist_refreshed_cookies
  2189-2221   _pick_checked_pull_proxy
 11028-11043  _pin_auth_value
 11132-11133  _pin_clear_fail
 11096-11099  _pin_global_gesperrt
 11049-11060  _pin_hmac_schluessel
 11102-11109  _pin_locked
 11112-11129  _pin_note_fail
 11063-11084  _pin_ok
 21946-21971  _piper_pick_model
 22031-22096  _piper_say
 13060-13095  _post_json_threaded
 14030-14048  _probe_video_size
  2075-2092   _proc_is_recorder
 11890-11918  _proxy_pool_refresh_loop
  2155-2186   _proxy_report_recording
  9407-9491   _pruef_runde
  9366-9404   _pruefstand_melden
 26003-26014  _pruefung_verworfen
 12777-12779  _prune_stall_dumps
  2352-2358   _pull_proxy_still
 19046-19072  _push_notify
 11326-11328  _pwa_dir
 11739-11756  _quick_validate_proxy
 13126-13128  _quiet_hours_config
 11291-11324  _rate_guard
  2998-3026   _raumsperre_fragen
 18259-18265  _react_warn
  8207-8246   _reap_proc
 10981-10997  _rebinding_melden
 10100-10167  _rec_auto_abschalten
 10047-10097  _rec_frueh_getrennt
  9912-9992   _rec_kategorie_melden
  9995-10044  _rec_totstreak_fortschreiben
  2809-2831   _record_check_outcome
   837-839    _redact_stream_urls
 11817-11887  _refresh_proxy_pool
  2586-2677   _resolve_via_html
  3029-3225   _resolve_via_webcast_api_v2
  3293-3381   _resolve_via_ytdlp
 23949-24078  _resolve_youtube_ingest
  2562-2583   _resolver_stumm
 13411-13422  _restream_active_sources
 14495-14640  _restream_avatar_feeder_start
 14643-14653  _restream_avatar_feeder_stop
 20176-20314  _restream_chat_guardian
 13579-13664  _restream_chat_push
 13741-13751  _restream_chat_push_async
 14333-14350  _restream_chatbild_start
 27030-27085  _restream_durchreicher
 14823-14838  _restream_fueller_cmd
 14185-14311  _restream_html_overlay_start
 14353-14373  _restream_html_overlay_stop
 21059-21072  _restream_liste_abgleichen
 13370-13393  _restream_overlay_files
 20810-20842  _restream_platform_state
 21018-21053  _restream_resume_after_restart
 13695-13712  _restream_soll_schreiben
 13715-13738  _restream_status_schreiben
 14701-14773  _restream_tts_enqueue_wav
 13992-14024  _restream_tts_feeder
 13989-13990  _restream_tts_fifo_path
 14656-14683  _restream_tts_start
 14685-14699  _restream_tts_stop
 20848-21015  _restream_verify_loop
 22761-22773  _retention_loop
 22755-22758  _retention_scan
  2930-2932   _room_is_abo
  6444-6599   _run_ai_call
 12919-12932  _run_async_from_flask
 27991-27999  _run_selfcheck_and_exit
 22776-22787  _s3_client
  8709-8779   _safe_send
  5323-5339   _sample_net_throughput
 27971-27988  _sc_bericht
 27912-27968  _sc_dienste
 27819-27909  _sc_ki_und_stimme
 27770-27816  _sc_umgebung
  2875-2905   _schedule_next_check
 22709-22752  _scheduler_loop
  4567-4569   _schema_pk
 12935-12940  _scraper_session
 24652-24691  _screen_full
 12317-12354  _sec_headers
  2546-2548   _select_stream_from_data_section
 27680-27767  _selfcheck
  9768-9802   _send_live_notice
  1438-1442   _should_defer_upload
 23301-23339  _shrink_for_discord
 11331-11364  _sicheres_ziel
 22589-22627  _sicherheits_erinnerung_loop
 26723-26740  _sign_health_check
 26743-26762  _sign_health_loop
  5099-5129   _sitzung_bestimmen
 21308-21318  _sparen_lage
  8322-8333   _spawn
 28424-28454  _spawn_from_flask
 26017-26023  _speicher_maps
 26026-26041  _speicher_pflegen
 19354-19652  _start_chat_listener
 25986-26000  _start_gesperrt
 12899-12916  _start_loop_watchdog
 12203-12252  _stats_loop
 12182-12185  _stats_output_path
 12188-12200  _stats_write
 21983-21997  _stimme_saubern
 22004-22028  _stimme_schon_gesagt
  9347-9363   _storage_cleanup_loop
 26782-26789  _story_for
  3824-3830   _stream_url_expiry
  3832-3837   _stream_url_ttl
 17300-17307  _streamer_persona_get
 22893-23051  _system_backup
 23060-23090  _system_backup_loop
 12737-12755  _task_auf_bot_schleife
 25531-25547  _telegram_befehlsmenue
  8390-8436   _telegram_polling_fehler
 25563-25598  _telegram_starten
  1496-1523   _telegram_ziele
 11691-11730  _test_proxy
 12113-12129  _testpush_resolve_live
 20070-20072  _text_schreiben
  7976-7984   _tg_botname
  7934-7973   _tg_ki_dialog
  9820-9830   _tg_migriert_laden
  9816-9817   _tg_migriert_pfad
  8685-8706   _tg_sprache_setzen
  9630-9640   _tg_topics_load_into_mem
  9627-9628   _tg_topics_path
  9642-9649   _tg_topics_save
 11000-11010  _token_ok
  9727-9743   _topic_anlegen
  9652-9659   _topic_forget
 13146-13157  _tracking_max_duration
  4829-4843   _tracking_remove_cleanup
  4860-4872   _tracking_resume_cleanup
  1883-1906   _try_attach_file_handler
 21973-21981  _tts_cleanup
 26442-26462  _tunnel_lage
 26603-26655  _tunnel_wacht_loop
 21476-21529  _twitch_channel_status
 24694-24842  _twitch_chat_loop
 23737-23750  _twitch_clip_versuchen
 24505-24611  _twitch_eventsub_loop
  1627-1647   _upload_queue_abarbeiten
  1474-1494   _upload_queue_add
  1592-1600   _upload_queue_count
  1650-1694   _upload_queue_eintrag
  1444-1448   _upload_queue_load
  1697-1730   _upload_queue_nachher
  1434-1436   _upload_queue_path
  1577-1581   _upload_queue_remove
  1468-1472   _upload_queue_save
  1451-1466   _upload_queue_schreibbar
  1584-1590   _upload_queue_update
 10218-10242  _upload_rest_sichern
  1602-1624   _upload_window_loop
  8180-8187   _uptime_s
 13347-13356  _url_host
  3498-3596   _url_nachschlag
   917-921    _usage_record_claude
 26895-26917  _v37_pause_source
 26859-26869  _v37_restream_restart
 26872-26892  _v37_unpause_source
  8608-8652   _verbindung_verloren
  7125-7168   _viewer_sample_loop
 11136-11139  _wants_html
  8190-8204   _warn_empty_env
 26249-26374  _watchdog_loop
 24222-24230  _wchat_thank_ok
 26570-26600  _werkzeug_wacht_loop
 19114-19152  _whisper_get_model
  8281-8289   _whisper_native_section
 18246-18252  _whisper_pool
 19246-19278  _whisper_segments
 19154-19170  _whisper_stumm
 19173-19243  _whisper_transcribe
 13828-13852  _write_restream_overlay
 13790-13825  _write_restream_overlay_async
 24866-24965  _youtube_api_chat_loop
 21532-21635  _youtube_api_status
 21638-21705  _youtube_channel_status
 24968-25134  _youtube_chat_loop
 23753-23778  _youtube_clip_versuchen
 24084-24097  _youtube_restream_autoconfig
 24100-24124  _youtube_restream_autoconfig_inner
 24191-24219  _youtube_send
 21769-21810  _youtube_set_channel
 24127-24161  _yt_access_token
 24164-24179  _yt_live_chat_id
 24187-24188  _yt_sendrate_cfg
 24845-24860  _yt_timeout
  3272-3273   _ytdlp_detect_available
  3288-3290   _ytdlp_einzeln
  3275-3286   _ytdlp_note_result
 12782-12784  _zombie_child_count
 26076-26093  _zustand_kennzahlen
  8056-8080   about
  4748-4752   add_ai_log_entry
  5137-5231   add_recording
  4804-4821   add_tracking
  6602-6635   ai
  4318-4415   ai_chat
  4514-4524   ai_history_append
  4526-4531   ai_history_clear
  4503-4512   ai_history_load
  4488-4501   ai_rate_limit_check
  6664-6672   aireset
 18609-18628  azrael_chat
 25139-25242  brain_cmd
  3840-3845   build_recording_cmd
  4824-4827   bulk_add_trackings
  7407-7466   bulkadd
  9494-9610   check_all_trackings
  4875-4887   claim_live_transition
 17393-18178  class KickModerator
 14883-17143  class RestreamManager
  5047-5048   class _AufnahmeLockVerloren
  8544-8605   class _KickClusterSuche
 12001-12043  classify_proxy_anonymity
  6710-6907   cleanup
  5600-5606   cleanup_old_recordings
  5072-5079   clear_recording
 23781-23802  clip_moment
  7529-7605   cookies_cmd
  7608-7651   cookies_datei_cmd
  4795-4801   count_trackings_for_chat
  4735-4746   decide_preferred_recorder
  6102-6249   diag
 25413-25474  einnahmen_cmd
  4696-4712   finish_recording_attempt
  4848-4850   get_all_active_trackings
  5233-5236   get_all_recordings
  4674-4677   get_archive_entry
  2392-2397   get_cookie_health
  5303-5309   get_event_log
  4719-4733   get_last_recording_attempt
  3599-3641   get_live_status
  5314-5317   get_priority_poll_interval
  4714-4717   get_recent_recording_attempts
  5238-5241   get_recording_by_id
  4007-4036   get_redis
  5594-5598   get_storage_stats
  5353-5355   get_tiktok_status_distribution
  4889-4898   get_tracking_state
  4845-4846   get_trackings_for_group
 10306-10777  handle_recording_finished
 25523-25528  hilfe_cmd
  4582-4647   init_db
  5876-5914   live
  8782-8812   live_check_worker
  4091-4138   llm_chat
  4248-4289   llm_chat_sync
  4233-4245   llm_list_models
  5262-5295   log_event
  2009-2042   log_recording_failure
  7801-7850   logs_cmd
 27391-27670  main
  6638-6661   on_ai_media
  7927-7931   on_ai_reply
  8039-8053   on_azrael_mention
  8085-8115   on_callback
  9875-9893   on_chat_migration
  7993-8006   on_link_video
 18634-18739  oracle_handle
  7690-7693   pause_tracking
  5649-5654   profile_keyboard
  5829-5873   quelle
  7752-7798   quota
  9270-9344   reaper_loop
  5349-5351   record_tiktok_status
  6677-6707   recstatus
  4038-4046   redis_get_json
  4049-4055   redis_set_json
 25550-25560  report_cmd
 12046-12048  report_proxy_result
  2680-2722   resolve_tiktok_live_stream
  7696-7699   resume_tracking
 25601-25854  run_bot
 12634-12728  run_flask
  4755-4761   save_tiktok_check
  5051-5070   set_recording_file
  4853-4857   set_tracking_paused
 25508-25520  spenden_cmd
  9899-9910   split_and_send_video
  5739-5781   start
  4680-4694   start_recording_attempt
  6910-6948   stats
  5518-5571   stop_manual_recording
  7702-7749   stoprec
  7049-7057   summary_cmd
  7853-7924   sysres
  6251-6395   teststream
  5783-5824   tiktok
  7469-7526   topusers
  5951-6008   track
  5916-5948   track_exact
  6033-6100   tracklist
  5382-5516   trigger_manual_recording
  4977-5012   try_acquire_recording_lock
 25477-25505  unpause_cmd
  6010-6031   untrack
 25297-25410  update_cmd
```

## nc/ — öffentliche Symbole

```
__init__.py            —
aacreparatur.py        asc_lc, class KeinTonkopf, class Tonkopf, dekodiert, gepolstert, kandidaten, reparieren, tonkopf
abo.py                 room_is_abo
abwehrlage.py          auswerten, configure, crowdsec_status, crowdsec_via_lapi, cscli_bin, cscli_path, darf_journal_lesen, ssh_angriffe, sudo_hinweis
admod.py               build_allowlist
aidb.py                add_log_entry, conv_messages
archive.py             add_archive_entry, andere_kopien, class BestandUnbekannt, compute_recording_fingerprint, configure, delete_archive_entry, dublette_loeschen, evaluate_archive_rule, finde_ohne_eintrag, get_archive_entries_paged, get_archive_entry, hat_quelle, run_archive_file_check, uebernehmen, unter_wurzel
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
avatarloop.py          blinzeln, ruhe_seit, schleife, zustand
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
envnum.py              clamp_float, clamp_int, env_float, env_int, env_int_range
eventlog.py            leeren, schreibe, stand
eventquery.py          build_query
evolution.py           analyze, build_dir, conf, configure, cycle, engineering_note, next_version, schnappschuesse, schnappschuesse_kappen, write_build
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
lagebild.py            bauen, dienst_quelle, dienste, dienste_lesen, restream_lage
lastvorsorge.py        freie_kerne, jung, startstufe
laufstand.py           befehl, veraltet, vergleich
ledger.py              add_entry, class LedgerError, crosscheck, ensure_schema, entries, export_csv, summary, verify_chain
leitstand.py           bauen, drohnen, ereignis, ereignisse, kette, tafeln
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
netstat.py             sum_bytes, throughput_kbps
news.py                absaetze, aktive_agenten, azrael_creator_take, build_items, class NewsConfig, class NewsState, collect_facts, config, configure, creator_activity, creator_dossier_generate, creator_facts_line, enabled, generate, item_id, merge, output_path, phrase, phrase_impl, read_items, render_json, should_generate, state, state_save, write_items
notes.py               add_annotation, delete_annotation, set_recording_note, set_tracking_notes, toggle_bookmark
oauthpage.py           kick, twitch
oauthredirect.py       configure, public_base_url, redirect_env, redirect_public, redirect_source, redirect_uri
oeffentlichestats.py   configure, public_stats
outcomes.py            get_outcome_breakdown
overlaybrowser.py      browser_cmd, class Dauerbrowser, class OverlayBrowserFehler, class SeiteNichtErreichbar, fifo_schreiben, lage, png_vollstaendig, teilen
overlaytext.py         alert_fuer, configure, follow_zeile, gehoert_zu, latest_popularity, ov_atomic_write, ov_bar, ov_oneline, overlay_src_ok, overlay_url, quelle_zeile, reaktion_fuer, ziele
pausenbild.py          art, class BildUngueltig, configure, datei, eigenes, entfernen, lage, masse, ordner, speichern, waehlen
persona.py             —
piper_voices.py        available, bin_pfad, configure, data_dir, list_voices, resolve, resolve_model_path, roots, voice_dirs, voice_roots
piperarbeiter.py       main
piperdienst.py         an, beenden, lage, sprechen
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
restreamcmd.py         build, chat_kasten, configure, drossel_avatar_aus, drossel_bitrate, drossel_canvas, drossel_fps, drossel_preset, drossel_zusatz, fueller, quell_eingang, schriftart, zubringer
restreamgesundheit.py  blind_markieren, frische_tee_fehler, marke_setzen
restreamliste.py       abgleichen, an, ausschliessen, zulassen
restreamstate.py       fueller_neu, guard, haken, laufende, layout_mode, mgr, pause_an, pause_aus, pausiert
restrend.py            rising_trend
retention.py           scan
revenue.py             is_revenue_platform, normalisieren, sql_in, tiktok_geschenk
schema.py              anlegen, create_schema, index_sicher, kollation_angleichen, modultabellen, parameter, spalten_nachziehen
schemastand.py         lege_an, lies, pruefe, schreibe, streng
schleifenlage.py       fehler, lage, neu
schnappschuss.py       class Schnappschuss
schriftzeichen.py      emoji_hinweis, emoji_pakete_fehlen, schrift_von, tabelle, vermutlich_unzeichenbar, vorbereiten, zeichenbar
scoring.py             build_report, compute_quality_score
scraper.py             class TikTokScraper, configure_scraper
sendebruecke.py        ausnahme_text, class Bruecke, class TsUmschreiber, ist_keyframe, pat_pmt_pid, pes_zeit, pid, pmt_stroeme, pmt_urteil, video_pid, weiche_grund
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
ytdlparbeiter.py       main
ytdlpdienst.py         alle_beenden, anzahl, ausfuehren, laeufe_max, lage
ytdlpurl.py            nur_frische, urls_aus_json
ytoauth.py             access_token, authorize_url, configure, exchange_code, forget, invalidate_access, revoke, set_channel, status, upload_clip
zeitglaetter.py        ausdruck, bsf_args, filter_text, verfuegbar
```

## brain/ — öffentliche Symbole

```
__init__.py            class Brain, get_brain
agents.py              class Agent, class AgentManager, class AnalyticsAgent, class DatabaseAgent, class DiskAgent, class GrafanaAgent, class HealthAgent, class LearningAgent, class PrometheusAgent, class ProxyHealthAgent, class RecordingAgent, class RecoveryAgent, class RestreamSentinelAgent, class ScoutAgent, class SentinelAgent, class SwapAgent, class ToxicityAgent, class UptimeAgent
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
