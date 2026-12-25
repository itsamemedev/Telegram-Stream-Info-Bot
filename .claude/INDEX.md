# NIGHTCRAWLER — Navigationskarte

Erzeugt von `python tools/ncpatch.py map`. Nach jeder Änderung an
Routen, Slash-Commands oder Top-Level-Funktionen neu erzeugen.
Zahlen sind Zeilennummern für `ncpatch show` / `ncpatch sym`.

## Flask-Routen in bot.py (34)

```
 12075  GET              /                                                dashboard
 13606  GET              /api/abo/status                                  api_abo_status
 13587  DELETE           /api/annotations/<int:aid>                       api_annotation_delete
 12692  GET              /api/automation/status                           api_automation_status
 12714  POST             /api/automation/toggle                           api_automation_toggle
 23043  GET              /api/channel/categories                          api_channel_categories
 23049  POST             /api/channel/set                                 api_channel_set
 22892  GET              /api/channels/status                             api_channels_status
 22600  GET/DELETE       /api/clip/<fn>                                   api_clip_file
 22583  GET              /api/clips                                       api_clips
 22629  POST/DELETE      /api/clips/clear                                 api_clips_clear
 22529  GET              /api/debug/threads                               api_debug_threads
 13592  GET              /api/events                                      api_events
 13083  GET              /api/events/stream                               api_events_stream
 12929  GET              /api/health                                      api_health
 22560  POST             /api/highlights/config                           api_highlights_config
 12005  POST             /api/login                                       dashboard_login_submit
 13824  GET/POST         /api/notifications/quiet-hours                   api_quiet_hours
 13012  GET              /api/notify/status                               api_notify_status
 13023  POST             /api/notify/test                                 api_notify_test
 13660  GET              /api/proxy/heatmap                               api_proxy_heatmap
 13637  GET              /api/proxy/trend                                 api_proxy_trend
 22647  GET              /api/tts/<fn>                                    api_tts_file
 23477  GET              /api/upload_window                               api_upload_window
 13185  GET              /archive/<int:eid>/download                      archive_download
 13211  GET              /download/<int:recording_id>                     download
 13144  GET              /health                                          health
 22397  GET              /healthz                                         healthz
 11996  GET              /login                                           dashboard_login_page
 12030  GET              /logout                                          dashboard_logout
 12037  GET              /manifest.webmanifest                            pwa_manifest
 23458  GET              /overlay                                         overlay_page
 12061  GET              /pwa-icon-<variant>.png                          pwa_icon
 12047  GET              /sw.js                                           pwa_service_worker
```

## Flask-Routen in Blueprints, nc/routes/ (369)

```
   196  GET              /api/active-recordings                           api_active_recordings   [nc/routes/auskunft.py]
   418  GET              /api/activity-pulse                              api_activity_pulse   [nc/routes/auskunft.py]
   196  GET              /api/ai-log                                      api_ai_log   [nc/routes/stats.py]
   166  GET              /api/ai-log/<int:entry_id>                       api_ai_log_detail   [nc/routes/stats.py]
  1072  GET              /api/ai/anomalies                                api_ai_anomalies   [nc/routes/ai.py]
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
  1313  GET              /api/ai/forecast-storage                         api_ai_forecast_storage   [nc/routes/ai.py]
  1345  GET              /api/ai/health-score/<username>                  api_ai_health_score   [nc/routes/ai.py]
   373  GET              /api/ai/models                                   api_ai_models   [nc/routes/ai.py]
  1028  GET              /api/ai/predict-golive/<username>                api_ai_predict_golive   [nc/routes/ai.py]
  1004  POST             /api/ai/query                                    api_ai_query   [nc/routes/ai.py]
  1178  GET              /api/ai/recommendations                          api_ai_recommendations   [nc/routes/ai.py]
  1226  GET              /api/ai/report                                   api_ai_report   [nc/routes/ai.py]
  1280  GET              /api/ai/retry-advice/<username>                  api_ai_retry_advice   [nc/routes/ai.py]
  1136  GET              /api/ai/segments                                 api_ai_segments   [nc/routes/ai.py]
   979  GET              /api/ai/skills                                   api_ai_skills   [nc/routes/ai.py]
   551  GET              /api/archive                                     api_archive   [nc/routes/archive.py]
   831  DELETE           /api/archive/<int:eid>                           api_archive_delete   [nc/routes/archive.py]
   698  POST             /api/archive/<int:eid>/rename                    api_archive_rename   [nc/routes/archive.py]
   681  POST             /api/archive/bulk-delete                         api_archive_bulk_delete   [nc/routes/archive.py]
   673  GET              /api/archive/check                               api_archive_check   [nc/routes/archive.py]
   485  GET              /api/archive/duplicates                          api_archive_duplicates   [nc/routes/archive.py]
   501  POST             /api/archive/duplicates/delete                   api_archive_duplicates_delete   [nc/routes/archive.py]
   882  POST             /api/archive/index/<int:rid>                     api_archive_index_one   [nc/routes/archive.py]
   403  GET              /api/archive/scan                                api_archive_scan   [nc/routes/archive.py]
   434  POST             /api/archive/scan/adopt                          api_archive_scan_adopt   [nc/routes/archive.py]
   845  GET              /api/archive/search                              api_archive_search   [nc/routes/archive.py]
   866  GET              /api/archive/status                              api_archive_status   [nc/routes/archive.py]
   732  POST             /api/archive/upload                              api_archive_upload   [nc/routes/archive.py]
    50  GET/POST         /api/audio/config                                api_audio_config   [nc/routes/audio.py]
    87  POST             /api/audio/testtone                              api_audio_testtone   [nc/routes/audio.py]
   310  GET/POST         /api/auto-archive-rules                          api_archive_rules   [nc/routes/wartung.py]
   335  DELETE           /api/auto-archive-rules/<int:rule_id>            api_archive_rule_delete   [nc/routes/wartung.py]
   340  POST             /api/auto-archive-rules/run                      api_archive_rules_run   [nc/routes/wartung.py]
   165  GET              /api/azrael/agents                               api_azrael_agents   [nc/routes/azrael.py]
   101  POST             /api/azrael/ask                                  api_azrael_ask   [nc/routes/azrael.py]
   223  GET/POST         /api/azrael/context                              api_azrael_context   [nc/routes/azrael.py]
   122  GET              /api/azrael/core                                 api_azrael_core   [nc/routes/azrael.py]
   344  POST             /api/azrael/live_pause                           api_azrael_live_pause   [nc/routes/azrael.py]
   330  GET              /api/azrael/live_status                          api_azrael_live_status   [nc/routes/azrael.py]
   352  POST             /api/azrael/live_test                            api_azrael_live_test   [nc/routes/azrael.py]
   176  GET              /api/azrael/memories                             api_azrael_memories   [nc/routes/azrael.py]
   420  POST             /api/azrael/persona                              api_azrael_persona_set   [nc/routes/azrael.py]
   411  GET              /api/azrael/personas                             api_azrael_personas   [nc/routes/azrael.py]
   316  GET              /api/azrael/piper_status                         api_azrael_piper_status   [nc/routes/azrael.py]
   192  POST             /api/azrael/react                                api_azrael_react   [nc/routes/azrael.py]
   232  GET              /api/azrael/reaction                             api_azrael_reaction   [nc/routes/azrael.py]
   244  GET              /api/azrael/reactions                            api_azrael_reactions   [nc/routes/azrael.py]
   375  GET              /api/azrael/transcript                           api_azrael_transcript   [nc/routes/azrael.py]
   282  POST             /api/azrael/tts_test                             api_azrael_tts_test   [nc/routes/azrael.py]
   268  GET              /api/azrael/voices                               api_azrael_voices   [nc/routes/azrael.py]
   382  GET/POST         /api/azrael/whisper_model                        api_azrael_whisper_model   [nc/routes/azrael.py]
   346  GET              /api/backoff-watch                               api_backoff_watch   [nc/routes/beobachtung.py]
   290  POST             /api/backup/run                                  api_backup_run   [nc/routes/wartung.py]
   256  GET              /api/backup/status                               api_backup_status   [nc/routes/wartung.py]
   239  POST             /api/backup/system                               api_backup_system   [nc/routes/wartung.py]
   395  GET              /api/bandwidth/live                              api_bandwidth_live   [nc/routes/auskunft.py]
   535  GET              /api/beobachtung/dienste                         api_beobachtung_dienste   [nc/routes/beobachtung.py]
   528  GET              /api/beobachtung/lage                            api_beobachtung_lage   [nc/routes/beobachtung.py]
   550  POST             /api/beobachtung/steuern                         api_beobachtung_steuern   [nc/routes/beobachtung.py]
   372  GET              /api/bookmarks                                   api_bookmarks_list   [nc/routes/auskunft.py]
   194  GET              /api/brain                                       api_brain   [nc/routes/brain.py]
   132  GET              /api/brain/alarms                                api_brain_alarms   [nc/routes/brain.py]
   117  GET              /api/brain/creator                               api_brain_creator   [nc/routes/brain.py]
    94  GET              /api/brain/graph                                 api_brain_graph   [nc/routes/brain.py]
   159  GET              /api/brain/growth                                api_brain_growth   [nc/routes/brain.py]
    81  GET              /api/brain/health                                api_brain_health   [nc/routes/brain.py]
    96  POST             /api/chat/send                                   api_chat_send   [nc/routes/chat.py]
    54  GET              /api/chat/send_status                            api_chat_send_status   [nc/routes/chat.py]
   175  GET              /api/checks                                      api_checks   [nc/routes/auskunft.py]
    40  GET              /api/cohost                                      api_cohost   [nc/routes/cohost.py]
    52  POST             /api/cohost/config                               api_cohost_config   [nc/routes/cohost.py]
    54  GET/POST         /api/collections                                 api_collections   [nc/routes/collections.py]
    89  POST/DELETE      /api/collections/<int:cid>                       api_collection_modify   [nc/routes/collections.py]
   126  GET              /api/collections/<int:cid>/trackings             api_collection_trackings   [nc/routes/collections.py]
   439  GET              /api/community/stats                             api_community_stats   [nc/routes/auskunft.py]
   564  POST             /api/config/restore                              api_config_restore   [nc/routes/settings.py]
   536  GET              /api/config/snapshot                             api_config_snapshot   [nc/routes/settings.py]
   261  GET              /api/cookies/age                                 api_cookies_age   [nc/routes/settings.py]
   196  POST             /api/cookies/bereinigen                          api_cookies_bereinigen   [nc/routes/settings.py]
   141  POST             /api/cookies/fetch                               api_cookies_fetch   [nc/routes/settings.py]
    78  GET              /api/cookies/health                              api_cookies_health   [nc/routes/settings.py]
    85  POST             /api/cookies/update                              api_cookies_update   [nc/routes/settings.py]
   492  GET              /api/data/export                                 api_data_export   [nc/routes/auskunft.py]
   282  GET              /api/db/export                                   api_db_export   [nc/routes/settings.py]
   309  POST             /api/db/import                                   api_db_import   [nc/routes/settings.py]
   407  POST             /api/db/restore/apply                            api_db_restore_apply   [nc/routes/settings.py]
   346  GET              /api/db/restore/list                             api_db_restore_list   [nc/routes/settings.py]
   364  POST             /api/db/restore/prepare                          api_db_restore_prepare   [nc/routes/settings.py]
   269  GET              /api/db/summary                                  api_db_summary   [nc/routes/settings.py]
   164  GET              /api/defense/attacks                             api_defense_attacks   [nc/routes/abwehr.py]
   125  GET              /api/defense/crowdsec                            api_defense_crowdsec   [nc/routes/abwehr.py]
   146  GET              /api/defense/fail2ban                            api_defense_fail2ban   [nc/routes/abwehr.py]
    91  GET              /api/defense/overview                            api_defense_overview   [nc/routes/abwehr.py]
   246  POST             /api/discord/announce                            api_discord_announce   [nc/routes/discord.py]
   172  GET              /api/discord/clips_week                          api_discord_clips_week   [nc/routes/discord.py]
   190  GET              /api/discord/community                           api_discord_community   [nc/routes/discord.py]
   162  GET              /api/discord/invite                              api_discord_invite   [nc/routes/discord.py]
    65  GET              /api/discord/overview                            api_discord_overview   [nc/routes/discord.py]
   138  POST             /api/discord/webhook_test                        api_discord_webhook_test   [nc/routes/discord.py]
    89  POST             /api/donations/add                               api_donations_add   [nc/routes/money.py]
   133  GET              /api/donations/manual                            api_donations_manual   [nc/routes/money.py]
   147  POST             /api/donations/manual/<int:rid>/delete           api_donations_manual_delete   [nc/routes/money.py]
    63  POST             /api/donations/reset                             api_donations_reset   [nc/routes/money.py]
   162  GET              /api/donations/summary                           api_donations_summary   [nc/routes/money.py]
    56  GET              /api/einstellungen                               api_einstellungen   [nc/routes/einstellungen.py]
    68  POST             /api/einstellungen                               api_einstellungen_setzen   [nc/routes/einstellungen.py]
   102  POST             /api/einstellungen/uebernehmen                   api_einstellungen_uebernehmen   [nc/routes/einstellungen.py]
    86  POST             /api/einstellungen/zuruecksetzen                 api_einstellungen_zuruecksetzen   [nc/routes/einstellungen.py]
   194  GET              /api/evolution/changelog                         api_evolution_changelog   [nc/routes/evolution.py]
   179  GET              /api/evolution/history                           api_evolution_history   [nc/routes/evolution.py]
    90  GET              /api/evolution/learned                           api_evolution_learned   [nc/routes/evolution.py]
   112  GET              /api/evolution/proposals                         api_evolution_proposals   [nc/routes/evolution.py]
   133  POST             /api/evolution/proposals/<int:pid>/dismiss       api_evolution_dismiss   [nc/routes/evolution.py]
   150  POST             /api/evolution/proposals/bulk                    api_evolution_bulk   [nc/routes/evolution.py]
    80  POST             /api/evolution/run                               api_evolution_run   [nc/routes/evolution.py]
   209  GET              /api/evolution/snapshots                         api_evolution_snapshots   [nc/routes/evolution.py]
    44  GET              /api/evolution/status                            api_evolution_status   [nc/routes/evolution.py]
   221  GET              /api/finanzamt/entries                           api_finanzamt_entries   [nc/routes/money.py]
   241  POST             /api/finanzamt/entry                             api_finanzamt_add   [nc/routes/money.py]
   268  GET              /api/finanzamt/export.csv                        api_finanzamt_csv   [nc/routes/money.py]
   390  GET              /api/forecast/storage                            api_forecast_storage   [nc/routes/auskunft.py]
   289  GET              /api/freeai/status                               api_freeai_status   [nc/routes/auskunft.py]
    37  GET              /api/health-score                                api_health_score   [nc/routes/health.py]
   410  GET              /api/heatmap/lives/<username>                    api_heatmap_lives   [nc/routes/auskunft.py]
   405  GET              /api/heatmap/recordings                          api_heatmap_recordings   [nc/routes/auskunft.py]
   481  GET              /api/highlights                                  api_highlights   [nc/routes/auskunft.py]
    64  GET              /api/i18n/katalog                                api_i18n_katalog   [nc/routes/i18n.py]
    53  GET              /api/i18n/sprachen                               api_i18n_sprachen   [nc/routes/i18n.py]
   307  GET              /api/i18n/uebersetzer.js                         api_i18n_js   [nc/routes/i18n.py]
    77  POST             /api/i18n/waehlen                                api_i18n_waehlen   [nc/routes/i18n.py]
   163  GET              /api/insights/activity-clock                     api_insights_activity_clock   [nc/routes/insights.py]
    46  GET              /api/insights/best-times/<username>              api_insights_best_times   [nc/routes/insights.py]
   153  GET              /api/insights/catch-rate                         api_insights_catch_rate   [nc/routes/insights.py]
   128  GET              /api/insights/growth/<username>                  api_insights_growth   [nc/routes/insights.py]
   184  GET              /api/insights/leaderboard                        api_insights_leaderboard   [nc/routes/insights.py]
    79  GET              /api/insights/reliability                        api_insights_reliability   [nc/routes/insights.py]
   102  GET              /api/insights/session-stats                      api_insights_session_stats   [nc/routes/insights.py]
   224  GET              /api/insights/storage-by-streamer                api_insights_storage_by_streamer   [nc/routes/insights.py]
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
   125  POST             /api/kickmod/config                              api_kickmod_config   [nc/routes/kickmod.py]
   152  POST             /api/kickmod/import_badwords                     api_kickmod_import_badwords   [nc/routes/kickmod.py]
   173  GET              /api/kickmod/learned                             api_kickmod_learned   [nc/routes/kickmod.py]
   204  POST             /api/kickmod/learned/clear                       api_kickmod_learned_clear   [nc/routes/kickmod.py]
   180  POST             /api/kickmod/learned/promote                     api_kickmod_learned_promote   [nc/routes/kickmod.py]
   244  POST             /api/kickmod/say                                 api_kickmod_say   [nc/routes/kickmod.py]
   210  POST             /api/kickmod/start                               api_kickmod_start   [nc/routes/kickmod.py]
    87  GET              /api/kickmod/status                              api_kickmod_status   [nc/routes/kickmod.py]
   228  POST             /api/kickmod/stop                                api_kickmod_stop   [nc/routes/kickmod.py]
    66  GET              /api/lagebild                                    api_lagebild   [nc/routes/lagebild.py]
   200  GET              /api/leitstand                                   api_leitstand   [nc/routes/leitstand.py]
   424  GET              /api/loyalty/leaderboard                         api_loyalty_leaderboard   [nc/routes/auskunft.py]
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
   226  GET              /api/moderation/feed                             api_moderation_feed   [nc/routes/stats.py]
   101  POST             /api/news/config                                 api_news_config   [nc/routes/news.py]
    67  GET              /api/news/creators                               api_news_creators   [nc/routes/news.py]
    78  POST             /api/news/creators/generate                      api_news_creators_generate   [nc/routes/news.py]
   148  POST             /api/news/generate-now                           api_news_generate_now   [nc/routes/news.py]
   143  GET              /api/news/items                                  api_news_items   [nc/routes/news.py]
   134  GET              /api/news/preview                                api_news_preview   [nc/routes/news.py]
    54  GET              /api/news/status                                 api_news_status   [nc/routes/news.py]
    93  POST             /api/news/toggle                                 api_news_toggle   [nc/routes/news.py]
   245  GET              /api/ops/audit                                   api_ops_audit   [nc/routes/ops.py]
   312  GET              /api/ops/db-stats                                api_ops_db_stats   [nc/routes/ops.py]
   335  GET              /api/ops/disk-breakdown                          api_ops_disk_breakdown   [nc/routes/ops.py]
   197  GET              /api/ops/errors                                  api_ops_errors   [nc/routes/ops.py]
   258  GET              /api/ops/healthcheck                             api_ops_healthcheck   [nc/routes/ops.py]
   507  GET              /api/ops/log-tail                                api_ops_log_tail   [nc/routes/ops.py]
    86  GET              /api/ops/logtail                                 api_ops_logtail   [nc/routes/ops.py]
   174  GET              /api/ops/metrics                                 api_ops_metrics   [nc/routes/ops.py]
   157  GET              /api/ops/resource_history                        api_ops_resource_history   [nc/routes/ops.py]
   373  GET              /api/ops/version                                 api_ops_version   [nc/routes/ops.py]
   239  GET              /api/outcomes                                    api_outcomes   [nc/routes/auskunft.py]
   327  POST             /api/overlay/config                              api_overlay_config   [nc/routes/overlay.py]
   294  POST             /api/overlay/event                               api_overlay_event   [nc/routes/overlay.py]
   181  GET              /api/overlay/state                               api_overlay_state   [nc/routes/overlay.py]
   271  GET              /api/profile/<username>                          api_profile   [nc/routes/beobachtung.py]
   610  POST             /api/profile/lookup-bulk                         api_profile_lookup_bulk   [nc/routes/beobachtung.py]
   568  GET              /api/profile/snapshots/<username>                api_profile_snapshots   [nc/routes/beobachtung.py]
   300  GET              /api/public/stats                                api_public_stats   [nc/routes/auskunft.py]
   145  GET              /api/pulse                                       api_pulse   [nc/routes/auskunft.py]
  1000  GET              /api/rec/classify/<int:rec_id>                   api_rec_classify   [nc/routes/recordings.py]
  1157  GET              /api/rec/compress-candidates                     api_rec_compress_candidates   [nc/routes/recordings.py]
  1185  GET              /api/rec/orphans                                 api_rec_orphans   [nc/routes/recordings.py]
  1205  POST             /api/rec/orphans/clean                           api_rec_orphans_clean   [nc/routes/recordings.py]
   987  GET              /api/rec/quality/<int:rec_id>                    api_rec_quality   [nc/routes/recordings.py]
  1103  POST             /api/rec/retention/apply                         api_rec_retention_apply   [nc/routes/recordings.py]
  1056  POST             /api/rec/retention/preview                       api_rec_retention_preview   [nc/routes/recordings.py]
  1017  GET              /api/rec/timeline/<username>                     api_rec_timeline   [nc/routes/recordings.py]
   339  GET              /api/recording-attempts                          api_recording_attempts   [nc/routes/auskunft.py]
   655  GET/POST         /api/recordings/<int:rid>/annotations            api_recording_annotations   [nc/routes/recordings.py]
    88  GET              /api/recordings/<int:rid>/ausschnitt             api_recording_ausschnitt   [nc/routes/suche.py]
   650  POST             /api/recordings/<int:rid>/bookmark               api_recording_bookmark   [nc/routes/recordings.py]
   112  POST             /api/recordings/<int:rid>/clip                   api_recording_clip   [nc/routes/suche.py]
   133  GET              /api/recordings/<int:rid>/clip                   api_recording_clip_lage   [nc/routes/suche.py]
   698  POST             /api/recordings/<int:rid>/fingerprint            api_recording_fingerprint   [nc/routes/recordings.py]
   579  GET              /api/recordings/<int:rid>/inspect                api_recording_inspect   [nc/routes/recordings.py]
   915  POST             /api/recordings/<int:rid>/label                  api_recording_label   [nc/routes/recordings.py]
   672  GET              /api/recordings/<int:rid>/manifest               api_recording_manifest   [nc/routes/recordings.py]
   633  GET/POST/DELETE  /api/recordings/<int:rid>/notes                  api_recording_notes   [nc/routes/recordings.py]
   606  GET              /api/recordings/<int:rid>/quality                api_recording_quality   [nc/routes/recordings.py]
   889  POST             /api/recordings/<int:rid>/rating                 api_recording_rating   [nc/routes/recordings.py]
   752  POST             /api/recordings/<int:rid>/restore                api_recording_restore   [nc/routes/recordings.py]
   848  POST             /api/recordings/<int:rid>/star                   api_recording_star   [nc/routes/recordings.py]
    69  GET              /api/recordings/<int:rid>/text                   api_recording_text   [nc/routes/suche.py]
   747  POST             /api/recordings/<int:rid>/trash                  api_recording_trash   [nc/routes/recordings.py]
   680  GET              /api/recordings/<int:rid>/waveform               api_recording_waveform   [nc/routes/recordings.py]
   469  POST             /api/recordings/<int:tracking_id>/stop           api_recording_stop   [nc/routes/recordings.py]
   932  GET              /api/recordings/by-label/<label>                 api_recordings_by_label   [nc/routes/recordings.py]
   557  GET              /api/recordings/daily                            api_recordings_daily   [nc/routes/recordings.py]
   810  POST             /api/recordings/dedup-scan                       api_dedup_scan   [nc/routes/recordings.py]
   965  GET              /api/recordings/disconnects                      api_recording_disconnects   [nc/routes/recordings.py]
   950  GET              /api/recordings/labels                           api_recordings_labels   [nc/routes/recordings.py]
   513  GET              /api/recordings/list                             api_recordings_list   [nc/routes/recordings.py]
   742  POST             /api/recordings/manual/<int:mid>/stop            api_manual_stop   [nc/routes/recordings.py]
   728  GET              /api/recordings/manual/list                      api_manual_list   [nc/routes/recordings.py]
   711  POST             /api/recordings/manual/start                     api_manual_start   [nc/routes/recordings.py]
   768  GET              /api/recordings/overview                         api_recordings_overview   [nc/routes/recordings.py]
  1364  GET              /api/recordings/session/<sid>                    api_recording_session   [nc/routes/recordings.py]
  1534  POST             /api/recordings/session/<sid>/join               api_recording_session_join   [nc/routes/recordings.py]
  1328  GET              /api/recordings/sessions                         api_recording_sessions   [nc/routes/recordings.py]
   868  GET              /api/recordings/starred                          api_recordings_starred   [nc/routes/recordings.py]
   757  GET              /api/recordings/trash                            api_trash_list   [nc/routes/recordings.py]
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
   624  POST             /api/schedule/add                                api_schedule_add   [nc/routes/settings.py]
   612  GET              /api/schedule/list                               api_schedule_list   [nc/routes/settings.py]
   648  POST             /api/schedule/remove                             api_schedule_remove   [nc/routes/settings.py]
    67  POST             /api/scheduler/add                               api_scheduler_add   [nc/routes/scheduler.py]
    88  POST             /api/scheduler/delete                            api_scheduler_delete   [nc/routes/scheduler.py]
    54  GET              /api/scheduler/list                              api_scheduler_list   [nc/routes/scheduler.py]
   104  POST             /api/scheduler/toggle                            api_scheduler_toggle   [nc/routes/scheduler.py]
   358  GET              /api/search                                      api_search   [nc/routes/auskunft.py]
    95  GET              /api/selftest                                    api_selftest   [nc/routes/selbsttest.py]
   452  GET              /api/shield/stats                                api_shield_stats   [nc/routes/auskunft.py]
   129  GET              /api/stats                                       api_stats   [nc/routes/stats.py]
   220  GET              /api/stats/failures-by-pattern                   api_failures_by_pattern   [nc/routes/stats.py]
   215  GET              /api/stats/tiktok-status                         api_tiktok_status   [nc/routes/stats.py]
   282  GET              /api/stats/timeline                              api_stats_timeline   [nc/routes/stats.py]
   114  GET              /api/storage                                     api_storage   [nc/routes/wartung.py]
   120  POST             /api/storage/cleanup                             api_storage_cleanup   [nc/routes/wartung.py]
   581  GET              /api/stream/inspect/<username>                   api_stream_inspect   [nc/routes/beobachtung.py]
   400  GET              /api/stream/timeline                             api_stream_timeline   [nc/routes/beobachtung.py]
   430  GET              /api/stream/transcript                           api_stream_transcript   [nc/routes/beobachtung.py]
   127  GET              /api/streamer/compare                            api_streamer_compare   [nc/routes/streamer.py]
   275  POST             /api/streamer/delete/<username>                  api_streamer_delete   [nc/routes/streamer.py]
    89  GET              /api/streamer/detail                             api_streamer_detail   [nc/routes/streamer.py]
   300  GET              /api/streamer/digest/<username>                  api_streamer_digest   [nc/routes/streamer.py]
   231  GET              /api/streamer/dormant                            api_streamer_dormant   [nc/routes/streamer.py]
   255  GET              /api/streamer/exists/<username>                  api_streamer_exists   [nc/routes/streamer.py]
   186  GET              /api/streamer/journal/<username>                 api_streamer_journal   [nc/routes/streamer.py]
   151  GET/POST         /api/streamer/priority/<username>                api_streamer_priority   [nc/routes/streamer.py]
   211  GET              /api/streamer/watchlist                          api_streamer_watchlist   [nc/routes/streamer.py]
    57  GET              /api/streamers/wall                              api_streamers_wall   [nc/routes/streamer.py]
    44  GET              /api/suche                                       api_suche   [nc/routes/suche.py]
   220  GET              /api/summary/preview                             api_summary_preview   [nc/routes/auskunft.py]
    76  GET              /api/system                                      api_system   [nc/routes/systemlage.py]
   117  GET              /api/system-resources                            api_system_resources   [nc/routes/health.py]
   180  GET              /api/system/check_timing                         api_check_timing   [nc/routes/systemlage.py]
   120  GET              /api/system/config_drift                         api_config_drift   [nc/routes/systemlage.py]
   143  GET              /api/system/config_snapshot                      api_system_config_snapshot   [nc/routes/systemlage.py]
   245  GET              /api/system/preflight                            api_system_preflight   [nc/routes/systemlage.py]
   107  GET              /api/system/preflight_history                    api_system_preflight_history   [nc/routes/systemlage.py]
   382  GET              /api/system/resilience                           api_system_resilience   [nc/routes/systemlage.py]
   385  GET              /api/tags                                        api_tags_list   [nc/routes/auskunft.py]
   190  GET              /api/top                                         api_top   [nc/routes/auskunft.py]
   241  GET              /api/trackings                                   api_trackings   [nc/routes/trackings.py]
   464  POST             /api/trackings/<int:tid>/collection              api_tracking_collection   [nc/routes/trackings.py]
   493  POST             /api/trackings/<int:tid>/max-duration            api_tracking_max_duration   [nc/routes/trackings.py]
   411  GET/POST         /api/trackings/<int:tid>/priority                api_tracking_priority   [nc/routes/trackings.py]
   426  POST             /api/trackings/<int:tid>/quick-restart           api_tracking_quick_restart   [nc/routes/trackings.py]
   522  GET              /api/trackings/<int:tid>/settings                api_tracking_settings   [nc/routes/trackings.py]
   397  GET/POST/DELETE  /api/trackings/<int:tid>/tags                    api_tracking_tags   [nc/routes/trackings.py]
   272  POST             /api/trackings/<int:tracking_id>/notes           api_tracking_notes   [nc/routes/trackings.py]
   317  POST             /api/trackings/<int:tracking_id>/pause           api_tracking_pause   [nc/routes/trackings.py]
   341  POST             /api/trackings/<int:tracking_id>/recheck         api_tracking_recheck   [nc/routes/trackings.py]
   328  POST             /api/trackings/<int:tracking_id>/resume          api_tracking_resume   [nc/routes/trackings.py]
   168  POST             /api/trackings/bulk                              api_trackings_bulk   [nc/routes/trackings.py]
   286  GET              /api/trackings/export                            api_trackings_export   [nc/routes/trackings.py]
   137  GET              /api/trackings/groups                            api_trackings_groups   [nc/routes/trackings.py]
   378  GET              /api/trackings/tags-map                          api_trackings_tags_map   [nc/routes/trackings.py]
   435  GET              /api/trackings/watchlist-export                  api_watchlist_export   [nc/routes/trackings.py]
   266  GET              /api/trend-7d                                    api_trend_7d   [nc/routes/auskunft.py]
   127  POST             /api/tunnel/set                                  api_tunnel_set   [nc/routes/ops.py]
   106  GET              /api/tunnel/status                               api_tunnel_status   [nc/routes/ops.py]
   138  POST             /api/tunnel/test                                 api_tunnel_test   [nc/routes/ops.py]
   119  POST             /api/tunnel/toggle                               api_tunnel_toggle   [nc/routes/ops.py]
   125  GET              /api/twitch/oauth/callback                       api_twitch_oauth_callback   [nc/routes/twitch.py]
    77  POST             /api/twitch/oauth/redirect                       api_twitch_oauth_redirect   [nc/routes/twitch.py]
   101  GET              /api/twitch/oauth/start                          api_twitch_oauth_start   [nc/routes/twitch.py]
    55  GET              /api/twitch/oauth/status                         api_twitch_oauth_status   [nc/routes/twitch.py]
   440  GET              /api/update/backups                              api_update_backups   [nc/routes/ops.py]
   401  GET              /api/update/check                                api_update_check   [nc/routes/ops.py]
   463  GET              /api/update/restart                              api_update_restart_lage   [nc/routes/ops.py]
   477  POST             /api/update/restart                              api_update_restart   [nc/routes/ops.py]
   445  POST             /api/update/rollback                             api_update_rollback   [nc/routes/ops.py]
   427  POST             /api/update/start                                api_update_start   [nc/routes/ops.py]
   420  GET              /api/update/status                               api_update_status   [nc/routes/ops.py]
   252  GET              /api/userstats                                   api_userstats   [nc/routes/auskunft.py]
   309  GET              /api/version                                     api_version   [nc/routes/auskunft.py]
    54  GET/POST         /api/webhooks                                    api_webhooks   [nc/routes/webhooks.py]
    94  DELETE           /api/webhooks/<int:wid>                          api_webhook_delete   [nc/routes/webhooks.py]
   125  POST             /api/webhooks/<int:wid>/test                     api_webhook_test   [nc/routes/webhooks.py]
   109  POST             /api/webhooks/<int:wid>/toggle                   api_webhook_toggle   [nc/routes/webhooks.py]
   131  GET              /api/youtube/oauth/callback                      api_youtube_oauth_callback   [nc/routes/youtube.py]
   152  POST             /api/youtube/oauth/forget                        api_youtube_oauth_forget   [nc/routes/youtube.py]
   164  POST             /api/youtube/oauth/logout                        api_youtube_oauth_logout   [nc/routes/youtube.py]
    89  POST             /api/youtube/oauth/redirect                      api_youtube_oauth_redirect   [nc/routes/youtube.py]
   113  GET              /api/youtube/oauth/start                         api_youtube_oauth_start   [nc/routes/youtube.py]
    67  GET              /api/youtube/oauth/status                        api_youtube_oauth_status   [nc/routes/youtube.py]
   199  GET              /api/youtube/sendrate                            api_youtube_sendrate   [nc/routes/youtube.py]
    73  GET              /fonts/<name>                                    schrift   [nc/routes/schriften.py]
    66  GET              /fonts/schriften.css                             schriften_css   [nc/routes/schriften.py]
   472  GET              /metrics                                         api_prometheus_metrics   [nc/routes/beobachtung.py]
   143  GET              /overlay/chat                                    overlay_chatbild   [nc/routes/overlay.py]
   158  GET              /overlay/chat.json                               overlay_chatbild_daten   [nc/routes/overlay.py]
```

## Discord-Slash-Commands in discordbot.py (68)

```
  2933  /about                  Ueber diesen Bot
  1326  /ai                     
  2933  /aireset                KI-Kontext zuruecksetzen
  1824  /ask                    
  1459  /assign_role            
  1526  /ban                    
  2891  /botstats               
  2933  /brain                  Brain-Lage: Regeln, Agenten, Empfehlungen
  2933  /bulkadd                Mehrere User auf einmal tracken · a b c
  2933  /cleanup                Alte Aufnahmen aufraeumen
  2185  /clearwarns             
  2849  /clip                   
  2834  /clipoftheweek          
  1972  /clips                  
  2933  /cookies                Cookie-Status — mit 'holen' selbst beziehen · [holen]
  1400  /create_category        
  1353  /create_channel         
  1444  /create_group           
  1415  /create_role            
  1377  /create_voice           
  1698  /daily                  
  2933  /diag                   Vollstaendige Diagnose
  2933  /einnahmen              Einnahmen und Spenden
  1862  /event                  
  1903  /events                 
  2041  /follow                 
  2021  /help                   
  1509  /kick                   
  1670  /leaderboard            
  2933  /live                   Live-Status sofort pruefen · @user
  1959  /livenow                
  2933  /logs                   Letzte Fehler aus dem Log
  2933  /pause                  Tracking pausieren · @user
  1995  /post_test              
  1782  /profile                
  1561  /purge                  
  2933  /quelle                 Stream-Quellen eines Live-Nutzers messen (alle Wege, ffprobe
  2933  /quota                  Speicher-Quota
  1657  /rank                   
  1947  /recstatus              
  1473  /remove_role            
  2933  /report                 Azrael-Sentinel-Wochenreport
  1339  /restream_status        
  2933  /resume                 Tracking fortsetzen · @user
  1487  /set_channel_perms      
  1621  /setup_community        
  1638  /setup_targets          
  1933  /spenden                
  2082  /stats                  
  1298  /status                 
  2933  /stoprec                Laufende Aufnahme sauber beenden · @user
  2216  /streaminfo             
  2933  /suche                  In allen Aufnahmen suchen: Gesagtes, Chat, Notizen · ‹worte›
  2933  /summary                Tageszusammenfassung
  2933  /sysres                 System-Ressourcen
  2933  /teststream             Recorder-Selbsttest · @user
  2933  /tiktok                 Profil-Analyse eines TikTok-Accounts · ‹name›
  1540  /timeout                
  2107  /topstreamers           
  2933  /topusers               Top-Streamer nach Aufnahmen
  1198  /track                  
  2933  /track_exact            Exakten Usernamen tracken (ohne Korrektur) · ‹name›
  1311  /tracklist              
  2057  /unfollow               
  2933  /unpause                Auto-pausierte Quelle wieder aktivieren · @user
  1251  /untrack                
  2130  /warn                   
  2165  /warnings               
```

## Discord-Events in discordbot.py (4)

```
  3037  on_member_join
  2994  on_message
  2954  on_raw_reaction_add
  3074  on_ready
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
  2328-2379   _award_xp
  1575-1591   _bereiche_bericht
   571-582    _clip_kopieren
  2546-2575   _clip_week_leader
  2599-2610   _clipoftheweek_loop
   682-735    _clips_einsortieren
  3193-3257   _community_events_loop
   373-382    _dc_abbruch_melden
  2298-2304   _dc_bereit
  2255-2277   _dc_client
   356-370    _dc_fehlerart
  2280-2289   _dc_offen
  2307-2319   _dc_warten
  3296-3322   _disc_automod_check
   489-494    _disc_sprache_setzen
  2382-2430   _discord_ai_automod
   907-949    _discord_automod
  2433-2453   _discord_azrael_reply
  2750-3150   _discord_run_once
   263-340    _discord_start
  1039-1052   _eingabe_satz
   385-439    _ensure_discord_invite
  3156-3190   _ensure_error_channel
   518-531    _ensure_rank_roles
  1161-1175   _ensure_team_roles
  3260-3290   _error_channel_loop
   966-980    _follow_erlaubt
   625-629    _getrackte_nutzer
   959-963    _guard
   840-904    _handle_voice_ai
   497-515    _is_admin
   597-622    _link_video
  2498-2506   _liveboard_loop
   983-985    _name_ungueltig
  1055-1089   _on_level_up
   763-764    _par_chat_id
  2578-2596   _post_clip_of_week
  2509-2527   _post_weekly_digest
   534-560    _provision_base_channels
  1004-1024   _rang_pruefen
   988-1001   _rang_satz
  1939-2029   _reg_betrieb
  1594-1687   _reg_community_setup
  1690-1771   _reg_daily_profil
  1854-1926   _reg_events
  2032-2071   _reg_folgen
  1817-1851   _reg_frage
  1285-1341   _reg_info
  1501-1572   _reg_moderation
  1774-1814   _reg_profil
  1435-1498   _reg_rollen
  1344-1432   _reg_server
  1929-1936   _reg_spenden
  2074-2118   _reg_streamer
  2202-2252   _reg_system
  1189-1282   _reg_tracking
  2121-2199   _reg_verwarnungen
  1124-1158   _run_tg_handler
   826-837    _shim_chat_id
  2708-2737   _stern_an_telegram
  2740-2747   _stern_anspruch_zurueck
  2613-2705   _stern_highlight
   180-242    _uebernehmen
   585-594    _umzugsmarken
  2462-2495   _update_liveboard
  1027-1036   _vergabe_pruefen
   812-823    _voice_dauer
   783-790    _voice_max_s
   793-809    _voice_zulassen
  2530-2543   _weekly_digest_loop
   563-568    _ziel_guild
   632-679    _ziele_abgleichen
   744-760    _ziele_sync_loop
   738-741    _ziele_takt_min
   245-248    starte
```

## Top-Level-Symbole in bot.py (682 Funktionen, 4 Klassen)

```
 28521-28543  _abbruch_datenbank_unlesbar
 10964-10967  _ablauf_aus_cmd
  3073-3074   _abo_key
  3094-3112   _abo_probe_dump
 28783-28799  _abschied_wachen
 28802-28820  _abschluss
 28664-28701  _absturz_reste_sichern
 18483-18492  _ad_allowlist
 19513-19519  _agent_for
 19522-19538  _ai_telemetry
 20168-20186  _alert
 23903-23946  _alert_monitor_loop
 20914-20971  _alte_beilagen_einsammeln
 24354-24416  _announce_loop
  4025-4035   _anthropic_key
  4038-4040   _anthropic_model
 11503-11506  _arg_int
  3065-3070   _as_dict
 28186-28195  _async_exc_handler
 20391-20413  _audio_tap_cmd
 21483-21542  _audio_tap_melden
 20427-20451  _audio_tap_sammler
 24689-24738  _aufnahme_an_server
 10797-10839  _aufnahme_beim_stopp_sichern
 20856-20877  _aufnahme_chat_ausklang
 20837-20853  _aufnahme_chat_beginnen
 20999-21020  _aufnahme_chat_dienst
 21224-21296  _aufnahme_chat_einarbeiten
 20832-20834  _aufnahme_chat_modus
 21023-21072  _aufnahme_chat_nachtrag
 20880-20911  _aufnahme_chat_vormerken
 20990-20996  _aufnahme_chat_wecken
 10958-10961  _aufnahme_datei
 27298-27300  _aufnahme_deckel
 21075-21101  _aufnahme_fertigmachen
 24603-24672  _aufnahme_nach_discord
  1772-1793   _aufnahme_nachbereiten
 10842-10860  _aufnahme_platz_frei
 10872-10955  _aufnahme_stall_waechter
 10970-11014  _aufnahme_uebergeben
 10702-10756  _aufnahme_verteilen
 24326-24351  _aufnahmefenster_loop
 28630-28661  _aufnahmen_abschliessen
 28546-28609  _aufraeumen
 18468-18480  _aussprechen
 11795-11864  _auth_cookie
 11749-11791  _auth_guard
  2293-2298   _auto_on
 22228-22254  _auto_restream_loop
 15574-15607  _avatar_figur_anwenden
 15173-15186  _avatar_figur_melden
 15536-15571  _avatar_figur_tauschen
 15128-15170  _avatar_frames_laden
 15189-15227  _avatar_mund_laden
 15230-15246  _avatar_mundlage
  1341-1358   _avatar_pfade
 15249-15263  _avatar_satz_fehlt
 15341-15354  _avatar_satz_holen
 15331-15338  _avatar_satz_kennung
 15266-15328  _avatar_satz_laden
 25617-25620  _azrael_angesprochen
 18518-18531  _azrael_brain_kontext
 25785-25805  _azrael_broadcast_reply
 25568-25599  _azrael_chat_reply
 25540-25565  _azrael_chat_should_reply
 25698-25700  _azrael_gate_cfg
  4581-4597   _azrael_ki
 19541-19555  _azrael_live_state
  4600-4623   _azrael_lokal
 23341-23355  _azrael_overlay_state
 19597-19605  _azrael_persona_kern
 20074-20131  _azrael_proactive_loop
 25602-25614  _azrael_quote
 19368-19407  _azrael_reaction_to_chats
 25703-25710  _azrael_reply_all_chats
  4626-4641   _azrael_schweigt_melden
 25527-25537  _azrael_self_names
 25781-25782  _azrael_send_to
 15089-15125  _azrael_spricht
 15736-15749  _azrael_stimme_stumm
 19561-19594  _azrael_system
 24028-24031  _backup_active
 24109-24122  _backup_loop
  5997-6020   _betreiber_pruefen
 27391-27395  _betrieb
 28259-28268  _brain_crowdsec_snap
 28427-28430  _brain_db_health
 26590-26630  _brain_fragen
 23824-23833  _brain_growth_loop
 12204-12231  _brain_growth_snapshot
  2984-3018   _brain_hint_delay
 28331-28366  _brain_moderation_snap
  7239-7267   _brain_notify
 28433-28455  _brain_recording_snap
 28271-28328  _brain_restream_health
 28458-28471  _brain_tiktok_status_snap
 13058-13079  _browser_push
 14717-14726  _bruecke_leinwand
 15817-15821  _build_restream_cmd
  6023-6050   _can_stop_tracking
  2404-2426   _capture_set_cookies
 13690-13693  _cfg_get
 13696-13698  _cfg_set
 23000-23039  _channel_set_all
 25640-25643  _chat_antworten
 25623-25637  _chat_azrael
 14133-14136  _chat_connected
 14139-14155  _chat_disconnected
 20984-20987  _chat_einarbeiten_async
 19803-19823  _chat_hype
 10152-10182  _chat_is_forum
 25662-25692  _chat_ki_einstufen
 20798-20826  _chat_listener_abbauen
 19826-19838  _chat_meme_pruefen
 10365-10400  _chat_migriert
 10403-10404  _chat_migriert_async
 14169-14171  _chat_sanitize
 25740-25772  _chat_senden
 25775-25778  _chat_senden_ok
 14118-14130  _chat_stat
  4453-4465   _check_ai_models_sync
 12399-12442  _classify_pool_anonymity
   959-981    _claude_chat_sync_metered
 11548-11554  _client_ip
 25166-25180  _clip_chat_ass
 24500-24546  _clip_prune
 24549-24559  _clip_recfile_for
 25077-25154  _clip_schneiden
 25183-25189  _clip_should_velocity
 24741-24827  _clip_to_discord
 21185-21190  _clips_abwarten
  4235-4244   _close_ai_session
 25836-25845  _cohost_broadcast
 25821-25822  _cohost_cfg
 25873-25885  _cohost_fire_highlight
 25825-25833  _cohost_gate
 25848-25870  _cohost_highlight
  7654-7715   _cookie_alarm_loop
  2494-2495   _cookie_autofetch_info
  2478-2482   _cookie_autorefresh_info
 27856-27878  _cookie_bezug_loop
 27881-27906  _cookie_bezug_runde
  2381-2385   _cookie_header
 11557-11562  _cookie_sicher
  2507-2521   _cookies_selbst_holen
  4731-4733   _create_index_safe
  7557-7567   _daily_summary_loop
  3551-3576   _darf_ytdlp_nachschlagen
 13226-13247  _dashboard_adresse
 11577-11581  _dashboard_hostnamen
  1664-1694   _dashboard_trackings_umziehen
 25157-25163  _datei_weg
 23877-23900  _db_maintenance_loop
  7455-7502   _db_vacuum_loop
 13250-13259  _deck_intern_url
  1971-1982   _diag_path_owner
 19893-19938  _director_finalize
 21473-21480  _director_for
 19842-19890  _director_mark
 24979-24982  _disc_state_get
 24985-25000  _disc_state_set
 24675-24686  _discord_aufnahme_gilden
 23805-23814  _discord_bot_starten
 23768-23779  _discord_einladung_merken
 23817-23821  _discord_invite
 23782-23802  _discord_kontext
 24940-24976  _discord_live_thread
 20134-20140  _discord_notify
 23740-23765  _discord_ops_alert
 24838-24936  _discord_post_user
 24419-24425  _discord_stop
  7570-7651   _disk_alarm_loop
 27727-27778  _disk_autoclean
 28042-28055  _disk_guard_loop
 15068-15075  _drossel_hoeher
 15064-15065  _drossel_stufe
 15078-15086  _drossel_zuruecksetzen
 13428-13430  _dump_all_threads
 27398-27412  _einstellungen_startzeile
  2553-2634   _ensure_cookie_file_netscape
 10253-10256  _ensure_notify_topic
 12549-12586  _ensure_proxy_ready
 10192-10215  _ensure_topic
   796-798    _env_int
   801-803    _env_int_range
 20159-20165  _event_webhook
 13916-13929  _evolution_loop
  6746-6780   _extract_file_payload
  1646-1661   _fanout_ziele
 28823-28888  _fatal_vom_botteil
 27303-27318  _fd_grenze_anheben
  5456-5466   _fehler_text
 11494-11500  _feld_falsch_handler
 12298-12316  _fetch_proxy_list
 20767-20795  _fetch_tiktok_room_id
   883-886    _ff_cmd
 21198-21221  _ffprobe_masse
 14992-15008  _fifo_schreiber_wecken
 14780-14785  _find_chromium
  3946-3948   _find_external_recorder
  2697-2699   _find_stream_urls
 13739-13764  _fire_webhooks
  8689-8699   _fork_safe
   992-1005   _freeai_chat_sync_metered
  7848-7853   _fundclip_in_den_chat
  7828-7845   _fundclip_knopf
  7818-7825   _fundclip_senden
 19424-19431  _gesprochen_notieren
  4223-4232   _get_ai_session
  8517-8557   _get_live_info
  3394-3401   _get_resolve_semaphore
  9353-9757   _handle_single_tracking
 27511-27513  _hb
 27516-27533  _hb_while
 22514-22525  _healthz_fuer_aufrufer
 27557-27585  _heap_zurueckgeben
 11868-11885  _herkunft_guard
 14183-14185  _highlight_cfg
 14188-14217  _highlight_observe
 13262-13272  _htmlov_basis_url
 14852-14860  _htmlov_bild_schreiben
 14821-14849  _htmlov_dauerbrowser
 14800-14818  _htmlov_screenshot_cmd
 14788-14797  _htmlov_url
 20453-20463  _httpx_proxy
 13772-13784  _in_quiet_hours
 28486-28499  _init_db_oder_abbruch
 29496-29527  _install_fast_eventloop
 13433-13449  _install_faulthandler
 22274-22283  _intel_ensure_schema
 22362-22393  _intel_index_loop
 22295-22312  _intel_index_one
 22328-22359  _intel_index_runde
 22286-22292  _intel_semantic
  5975-5995   _is_authorized
  9056-9077   _is_dead
  2193-2200   _is_process_running
  7269-7276   _is_quiet_hours
  1494-1503   _is_upload_window
  5268-5283   _iso
 11565-11574  _ist_lokal
 25717-25718  _ist_orakel_befehl
 11477-11490  _json_error_handler
  6232-6243   _kein_handle_text
  4297-4316   _ki_nach_deckwahl
  4374-4383   _ki_rueckfall_melden
  8931-8938   _kick_cluster_gefunden
  8866-8928   _kick_cluster_weiter
  7318-7360   _kick_follower_count
  7302-7305   _kick_slug
  8836-8863   _kick_ws_pause
 28474-28483  _kickmod_boot
 11934-11951  _koerper_guard
 23235-23246  _kokoro_melden
 23249-23263  _kokoro_sagen
 27822-27825  _lagebild_discord_aufnahme
 27835-27839  _lagebild_kick_chat
 27828-27832  _lagebild_overlay
 27842-27844  _lagebild_spendenziel
 27809-27819  _lagebild_upload
 13801-13803  _latest_popularity
  2127-2136   _laufstand
 27997-28039  _laufstand_loop
 27435-27473  _leistung_erheben
 21976-21990  _leitungswacht_loop
  8404-8431   _link_video_senden
  9291-9302   _live_check_frist_melden
  9304-9331   _live_ende_global
 10305-10308  _live_melden
 10311-10334  _live_meldung_zustellen
  3128-3141   _live_ohne_stream
 21883-21932  _live_react_loop
 21545-21869  _live_react_worker
  9334-9350   _live_sitzung_fortsetzen
  3794-3908   _live_status_aufloesen
 19410-19421  _live_transcript_push
 21871-21881  _live_users
 19999-20071  _living_title_loop
 24034-24106  _local_backup_scan
  5182-5211   _lock_update
 11450-11473  _log_5xx
 27476-27508  _log_schleuse_pruefen
   873-880    _log_sicher
 15829-15841  _looks_like_codec_err
 15824-15826  _looks_like_source_expired
  8775-8784   _loop_erholt
  8741-8772   _loop_fehler
 13452-13461  _loop_heartbeat
 27209-27242  _loop_lag_monitor
 27256-27276  _loop_stockung_melden
 27279-27289  _loop_takt_starten
 13464-13537  _loop_watchdog_thread
 19304-19321  _loyalty_add
 19295-19301  _loyalty_get
 19324-19332  _loyalty_top
  5567-5586   _manual_status
  5650-5662   _manuell_fortsetzen
  5596-5599   _manuell_gesperrt
  5602-5647   _manuell_uebergeben
  9079-9080   _mark_dead
 12769-12785  _marketing_loop
 25721-25737  _maybe_handle_command
 28141-28165  _maybe_hype_clip
 24469-24497  _meme_klassifizieren
 21104-21106  _meme_reel_an
 21109-21182  _meme_zusammenschnitt
  4718-4723   _migrate_columns
 25649-25659  _mod_gescheitert
 25950-25961  _mod_is_exempt
 28502-28518  _mod_schalter_laden
 25964-25969  _mod_warn_first
 13958-13977  _modlog
 13941-13955  _modlog_schreiben
  1144-1146   _multistream_targets
 28704-28744  _nachlauf_nachholen
  1600-1601   _nachlauf_pfad
  1604-1613   _nachlauf_vermerk
  3579-3615   _nachschlag_ytdlp
  8702-8703   _nc_create_subprocess_exec
  8706-8707   _nc_create_subprocess_shell
 26684-26693  _neustart_hinweis
 12883-12900  _news_loop
 14000-14002  _normalize_ingest
  2915-2932   _note_check_duration
 10247-10250  _notify_topic_name
  4319-4324   _nur_free
  4327-4331   _nur_free_sync
  4334-4371   _nur_lokal_sync
  3119-3125   _offline_ergebnis
 11071-11093  _offline_melden
  3618-3641   _ohne_url_melden
 19446-19454  _oracle_memories
 19753-19787  _oracle_memorize
 19457-19470  _oracle_persona
 19439-19443  _oracle_recent_text
 14415-14416  _ov_atomic_write
 14406-14408  _ov_bar
 18405-18417  _ov_clip_text
 14411-14412  _ov_oneline
 14505-14566  _overlay_kanalweit
 23390-23451  _overlay_push
 14734-14777  _overlay_render_size
 14569-14596  _overlay_sendebild_schreiben
 14069-14073  _overlay_session_reset
 23357-23359  _overlay_src_ok
 14425-14437  _overlay_takt
 18498-18515  _own_invites
 20250-20265  _parakeet_melden
 14729-14731  _parse_size
 15801-15810  _pause_avatar_feeder
  8041-8074   _pause_resume_cmd
 15357-15361  _pause_ruht
  2432-2476   _persist_refreshed_cookies
  2335-2367   _pick_checked_pull_proxy
 11631-11646  _pin_auth_value
 11738-11739  _pin_clear_fail
 11702-11705  _pin_global_gesperrt
 11652-11663  _pin_hmac_schluessel
 11708-11715  _pin_locked
 11718-11735  _pin_note_fail
 11666-11690  _pin_ok
 23137-23162  _piper_pick_model
 23266-23335  _piper_say
 13701-13736  _post_json_threaded
 14696-14714  _probe_video_size
  2221-2238   _proc_is_recorder
  7520-7531   _protokoll_loop
  7505-7517   _protokolle_kuerzen
 12518-12546  _proxy_pool_refresh_loop
  2301-2332   _proxy_report_recording
  9896-9980   _pruef_runde
  9855-9893   _pruefstand_melden
 27342-27353  _pruefung_verworfen
 13418-13420  _prune_stall_dumps
  2498-2504   _pull_proxy_still
 20144-20156  _push_notify
 11954-11956  _pwa_dir
 12367-12384  _quick_validate_proxy
 13767-13769  _quiet_hours_config
 11897-11930  _rate_guard
  3144-3172   _raumsperre_fragen
 19265-19271  _react_warn
  8604-8643   _reap_proc
 11584-11600  _rebinding_melden
 10632-10699  _rec_auto_abschalten
 10579-10629  _rec_frueh_getrennt
 10444-10524  _rec_kategorie_melden
 10527-10576  _rec_totstreak_fortschreiben
  2955-2977   _record_check_outcome
   868-870    _redact_stream_urls
 12445-12515  _refresh_proxy_pool
  2732-2823   _resolve_via_html
  3175-3371   _resolve_via_webcast_api_v2
  3439-3527   _resolve_via_ytdlp
 25255-25348  _resolve_youtube_ingest
  2708-2729   _resolver_stumm
  7053-7082   _reste_entfernen
 14052-14063  _restream_active_sources
 15364-15520  _restream_avatar_feeder_start
 15523-15533  _restream_avatar_feeder_stop
 21299-21437  _restream_chat_guardian
 14220-14314  _restream_chat_push
 14391-14401  _restream_chat_push_async
 15011-15028  _restream_chatbild_start
 28369-28424  _restream_durchreicher
 15783-15798  _restream_fueller_cmd
 14863-14989  _restream_html_overlay_start
 15031-15051  _restream_html_overlay_stop
 22212-22225  _restream_liste_abgleichen
 14011-14034  _restream_overlay_files
 21935-21970  _restream_platform_state
 22163-22206  _restream_resume_after_restart
 14345-14362  _restream_soll_schreiben
 14365-14388  _restream_status_schreiben
 15659-15733  _restream_tts_enqueue_wav
 14642-14690  _restream_tts_feeder
 14639-14640  _restream_tts_fifo_path
 15610-15641  _restream_tts_start
 15643-15657  _restream_tts_stop
 21993-22160  _restream_verify_loop
 23999-24011  _retention_loop
 23993-23996  _retention_scan
  3076-3078   _room_is_abo
  6783-6942   _run_ai_call
 13560-13573  _run_async_from_flask
 29485-29493  _run_selfcheck_and_exit
 24014-24025  _s3_client
  9111-9164   _safe_send
  9188-9250   _safe_send_eins
  5530-5546   _sample_net_throughput
 29465-29482  _sc_bericht
 29406-29462  _sc_dienste
 29313-29403  _sc_ki_und_stimme
 29264-29310  _sc_umgebung
  3021-3051   _schedule_next_check
 23949-23990  _scheduler_loop
  4726-4728   _schema_pk
 13576-13581  _scraper_session
 12955-12995  _sec_headers
  2692-2694   _select_stream_from_data_section
 29168-29261  _selfcheck
 10259-10293  _send_live_notice
  1517-1521   _should_defer_upload
 24562-24600  _shrink_for_discord
 11959-11992  _sicheres_ziel
 23836-23874  _sicherheits_erinnerung_loop
 28062-28079  _sign_health_check
 28082-28101  _sign_health_loop
  5286-5316   _sitzung_bestimmen
 22494-22507  _sparen_lage
  8719-8730   _spawn
 29920-29950  _spawn_from_flask
 27356-27362  _speicher_maps
 27365-27380  _speicher_pflegen
  5256-5265   _staffel_eintragen
 11017-11048  _staffel_waechter
 28747-28767  _start_aufraeumen
 20465-20764  _start_chat_listener
 27321-27339  _start_gesperrt
 13540-13557  _start_loop_watchdog
 12831-12880  _stats_loop
 12810-12813  _stats_output_path
 12816-12828  _stats_write
 23222-23232  _stimme_laenge
 23174-23188  _stimme_saubern
 23195-23219  _stimme_schon_gesagt
 28612-28627  _stopp_einleiten
  9836-9852   _storage_cleanup_loop
 28121-28128  _story_for
  3970-3976   _stream_url_expiry
  3978-3983   _stream_url_ttl
 11051-11068  _stream_vorbei
 18450-18457  _streamer_persona_get
 24131-24291  _system_backup
 24300-24323  _system_backup_loop
  7534-7554   _taeglich
 13378-13396  _task_auf_bot_schleife
 26858-26874  _telegram_befehlsmenue
  8787-8833   _telegram_polling_fehler
 26890-26925  _telegram_starten
  1616-1643   _telegram_ziele
 12319-12358  _test_proxy
 12741-12757  _testpush_resolve_live
 21193-21195  _text_schreiben
  9174-9185   _tg_abgelehnt_melden
  8371-8379   _tg_botname
  9167-9171   _tg_html_modus
  8329-8368   _tg_ki_dialog
 10352-10362  _tg_migriert_laden
 10348-10349  _tg_migriert_pfad
  9082-9103   _tg_sprache_setzen
 10121-10131  _tg_topics_load_into_mem
 10118-10119  _tg_topics_path
 10133-10140  _tg_topics_save
 19944-19972  _titel_setzen
 19975-19996  _titel_verteilen
 11603-11613  _token_ok
 10218-10234  _topic_anlegen
 10143-10150  _topic_forget
 13787-13798  _tracking_max_duration
  4996-5010   _tracking_remove_cleanup
  5027-5039   _tracking_resume_cleanup
  2029-2052   _try_attach_file_handler
 23164-23172  _tts_cleanup
 27781-27801  _tunnel_lage
 27942-27994  _tunnel_wacht_loop
 22665-22716  _twitch_channel_status
 26055-26109  _twitch_chat_loop
 25006-25019  _twitch_clip_versuchen
 26020-26036  _twitch_ereignis
 25896-25942  _twitch_eventsub_loop
 26003-26017  _twitch_kanal
 26039-26052  _twitch_lesen
 25991-26000  _twitch_zugang
 26696-26736  _update_lauf
 26679-26681  _update_neustart
  1579-1597   _upload_nach_neustart
  1747-1769   _upload_queue_abarbeiten
  1553-1577   _upload_queue_add
  1712-1720   _upload_queue_count
  1796-1840   _upload_queue_eintrag
  1523-1527   _upload_queue_load
  1843-1876   _upload_queue_nachher
  1513-1515   _upload_queue_path
  1697-1701   _upload_queue_remove
  1547-1551   _upload_queue_save
  1530-1545   _upload_queue_schreibbar
  1704-1710   _upload_queue_update
 10759-10794  _upload_rest_sichern
  1722-1744   _upload_window_loop
  8577-8584   _uptime_s
 13988-13997  _url_host
  3644-3742   _url_nachschlag
   952-956    _usage_record_claude
 28234-28256  _v37_pause_source
 28198-28208  _v37_restream_restart
 28211-28231  _v37_unpause_source
  9005-9049   _verbindung_verloren
  7400-7444   _viewer_sample_loop
  5319-5333   _volltext_ablegen
 11742-11745  _wants_html
  8587-8601   _warn_empty_env
 27588-27713  _watchdog_loop
 25499-25507  _wchat_thank_ok
 27909-27939  _werkzeug_wacht_loop
 20191-20229  _whisper_get_model
  8678-8686   _whisper_native_section
 19252-19258  _whisper_pool
 20355-20389  _whisper_segments
 20231-20247  _whisper_stumm
 20268-20352  _whisper_transcribe
 14478-14502  _write_restream_overlay
 14440-14475  _write_restream_overlay_async
 26268-26313  _youtube_api_chat_loop
 22719-22813  _youtube_api_status
 22816-22888  _youtube_channel_status
 26316-26470  _youtube_chat_loop
 25022-25047  _youtube_clip_versuchen
 25354-25367  _youtube_restream_autoconfig
 25370-25394  _youtube_restream_autoconfig_inner
 25464-25496  _youtube_send
 22956-22997  _youtube_set_channel
 25397-25431  _yt_access_token
 25223-25252  _yt_api_get
 26176-26198  _yt_api_nachricht
 26154-26173  _yt_bezahlt
 26204-26265  _yt_chat_lesen
 25434-25452  _yt_live_chat_id
 26136-26138  _yt_loeschen
 26112-26123  _yt_moderieren
 26144-26151  _yt_seit
 25460-25461  _yt_sendrate_cfg
 26126-26133  _yt_timeout
  3418-3419   _ytdlp_detect_available
  3434-3436   _ytdlp_einzeln
  3421-3432   _ytdlp_note_result
 13423-13425  _zombie_child_count
  7363-7397   _zuschauer_holen
 27415-27432  _zustand_kennzahlen
  8451-8475   about
  4909-4913   add_ai_log_entry
  5341-5438   add_recording
  4965-4988   add_tracking
  6945-6978   ai
  4474-4573   ai_chat
  4673-4683   ai_history_append
  4685-4690   ai_history_clear
  4662-4671   ai_history_load
  4647-4660   ai_rate_limit_check
  7007-7015   aireset
 19608-19638  azrael_chat
 26475-26578  brain_cmd
  3986-3991   build_recording_cmd
  4991-4994   bulk_add_trackings
  7718-7782   bulkadd
  9983-10101  check_all_trackings
  5042-5054   claim_live_transition
 18534-19184  class KickModerator
 15844-18285  class RestreamManager
  5214-5215   class _AufnahmeLockVerloren
  8941-9002   class _KickClusterSuche
 12629-12671  classify_proxy_anonymity
  7085-7145   cleanup
  5916-5922   cleanup_old_recordings
  5239-5254   clear_recording
 25050-25074  clip_moment
  7916-7992   cookies_cmd
  7995-8038   cookies_datei_cmd
  4956-4962   count_trackings_for_chat
  4894-4907   decide_preferred_recorder
  6441-6588   diag
 26739-26801  einnahmen_cmd
  4855-4871   finish_recording_attempt
  5015-5017   get_all_active_trackings
  5440-5443   get_all_recordings
  4833-4836   get_archive_entry
  2538-2543   get_cookie_health
  5510-5516   get_event_log
  4878-4892   get_last_recording_attempt
  3745-3787   get_live_status
  5521-5524   get_priority_poll_interval
  4873-4876   get_recent_recording_attempts
  5445-5448   get_recording_by_id
  4163-4192   get_redis
  5910-5914   get_storage_stats
  5560-5562   get_tiktok_status_distribution
  5056-5065   get_tracking_state
  5012-5013   get_trackings_for_group
 11096-11416  handle_recording_finished
 26850-26855  hilfe_cmd
  4741-4806   init_db
  6192-6230   live
  9253-9283   live_check_worker
  4247-4294   llm_chat
  4404-4445   llm_chat_sync
  4389-4401   llm_list_models
  5469-5502   log_event
  2155-2188   log_recording_failure
  8188-8245   logs_cmd
 28891-29158  main
  6981-7004   on_ai_media
  8322-8326   on_ai_reply
  8434-8448   on_azrael_mention
  8480-8512   on_callback
 10407-10425  on_chat_migration
  8388-8401   on_link_video
 19644-19750  oracle_handle
  8077-8080   pause_tracking
  5965-5970   profile_keyboard
  6145-6189   quelle
  8139-8185   quota
  9759-9833   reaper_loop
  5556-5558   record_tiktok_status
  7020-7050   recstatus
  4194-4202   redis_get_json
  4205-4211   redis_set_json
 26877-26887  report_cmd
 12674-12676  report_proxy_result
  2826-2868   resolve_tiktok_live_stream
  8083-8086   resume_tracking
 26928-27189  run_bot
 13275-13369  run_flask
  4916-4922   save_tiktok_check
  5218-5237   set_recording_file
  5020-5024   set_tracking_paused
 26835-26847  spenden_cmd
 10431-10442  split_and_send_video
  6055-6097   start
  4839-4853   start_recording_attempt
  7148-7186   stats
  5833-5887   stop_manual_recording
  8089-8136   stoprec
  7785-7815   suche_cmd
  7287-7295   summary_cmd
  8248-8319   sysres
  6590-6734   teststream
  6099-6140   tiktok
  7856-7913   topusers
  6278-6340   track
  6246-6275   track_exact
  6372-6439   tracklist
  5665-5831   trigger_manual_recording
  5144-5179   try_acquire_recording_lock
 26804-26832  unpause_cmd
  6342-6370   untrack
 26633-26676  update_cmd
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
aufnahmefenster.py     dran, eintrag, lage, offen, uebersicht, versorgt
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
discordstate.py        invite, stand, state_get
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
fmt.py                 fmt_duration, fmt_size_mb, pre_table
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
koerper.py             antwort, art_von, class FeldFalsch, ganzzahl, ganzzahlliste, int_konverter, kein_objekt, text, textliste, zahl, zeitpunkt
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
naht.py                ende, pakete, pakete_cmd, stelle
netstat.py             sum_bytes, throughput_kbps
netzbild.py            bauen
neustart.py            eingetragen, haengende, haengende_manuelle, laufend, nachlauf_fertig, nachlauf_merken, nachlauf_ziele, rest_beenden, sitzungsbeginn, versuche_schliessen, zeiten
news.py                abgelehnt, absaetze, aktive_agenten, azrael_creator_take, build_items, class NewsConfig, class NewsState, collect_facts, config, configure, creator_activity, creator_dossier_generate, creator_facts_line, enabled, generate, item_id, merge, output_path, phrase, phrase_impl, read_items, render_json, should_generate, state, state_save, write_items
notes.py               add_annotation, delete_annotation, set_recording_note, set_tracking_notes, toggle_bookmark
oauthpage.py           kick, twitch
oauthredirect.py       configure, public_base_url, redirect_env, redirect_public, redirect_source, redirect_uri
oeffentlichestats.py   configure, public_stats
ortszeit.py            beginn, danach, einrichten, grenze, iso, jetzt, lage, logzeit, name, ort, parse_iso, satz, stunde_aus_utc, tag, tage, text, uhr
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
staffel.py             hat_daten, plan, uebergeben, wartet_auf_daten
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
zeitplan.py            faellig, letzter_termin, naechster_versuch, tageslauf, termin, wochenlauf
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
