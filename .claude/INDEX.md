# NIGHTCRAWLER — Navigationskarte

Erzeugt von `python tools/ncpatch.py map`. Nach jeder Änderung an
Routen, Slash-Commands oder Top-Level-Funktionen neu erzeugen.
Zahlen sind Zeilennummern für `ncpatch show` / `ncpatch sym`.

## Flask-Routen in bot.py (34)

```
 12554  GET              /                                                dashboard
 14102  GET              /api/abo/status                                  api_abo_status
 14083  DELETE           /api/annotations/<int:aid>                       api_annotation_delete
 13171  GET              /api/automation/status                           api_automation_status
 13193  POST             /api/automation/toggle                           api_automation_toggle
 23549  GET              /api/channel/categories                          api_channel_categories
 23555  POST             /api/channel/set                                 api_channel_set
 23398  GET              /api/channels/status                             api_channels_status
 23106  GET/DELETE       /api/clip/<fn>                                   api_clip_file
 23089  GET              /api/clips                                       api_clips
 23135  POST/DELETE      /api/clips/clear                                 api_clips_clear
 23035  GET              /api/debug/threads                               api_debug_threads
 14088  GET              /api/events                                      api_events
 13562  GET              /api/events/stream                               api_events_stream
 13408  GET              /api/health                                      api_health
 23066  POST             /api/highlights/config                           api_highlights_config
 12484  POST             /api/login                                       dashboard_login_submit
 14320  GET/POST         /api/notifications/quiet-hours                   api_quiet_hours
 13491  GET              /api/notify/status                               api_notify_status
 13502  POST             /api/notify/test                                 api_notify_test
 14156  GET              /api/proxy/heatmap                               api_proxy_heatmap
 14133  GET              /api/proxy/trend                                 api_proxy_trend
 23153  GET              /api/tts/<fn>                                    api_tts_file
 23983  GET              /api/upload_window                               api_upload_window
 13664  GET              /archive/<int:eid>/download                      archive_download
 13690  GET              /download/<int:recording_id>                     download
 13623  GET              /health                                          health
 22899  GET              /healthz                                         healthz
 12475  GET              /login                                           dashboard_login_page
 12509  GET              /logout                                          dashboard_logout
 12516  GET              /manifest.webmanifest                            pwa_manifest
 23964  GET              /overlay                                         overlay_page
 12540  GET              /pwa-icon-<variant>.png                          pwa_icon
 12526  GET              /sw.js                                           pwa_service_worker
```

## Flask-Routen in Blueprints, nc/routes/ (371)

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
   567  POST             /api/config/restore                              api_config_restore   [nc/routes/settings.py]
   539  GET              /api/config/snapshot                             api_config_snapshot   [nc/routes/settings.py]
   264  GET              /api/cookies/age                                 api_cookies_age   [nc/routes/settings.py]
   199  POST             /api/cookies/bereinigen                          api_cookies_bereinigen   [nc/routes/settings.py]
   144  POST             /api/cookies/fetch                               api_cookies_fetch   [nc/routes/settings.py]
    79  GET              /api/cookies/health                              api_cookies_health   [nc/routes/settings.py]
    88  POST             /api/cookies/update                              api_cookies_update   [nc/routes/settings.py]
   492  GET              /api/data/export                                 api_data_export   [nc/routes/auskunft.py]
   285  GET              /api/db/export                                   api_db_export   [nc/routes/settings.py]
   312  POST             /api/db/import                                   api_db_import   [nc/routes/settings.py]
   410  POST             /api/db/restore/apply                            api_db_restore_apply   [nc/routes/settings.py]
   349  GET              /api/db/restore/list                             api_db_restore_list   [nc/routes/settings.py]
   367  POST             /api/db/restore/prepare                          api_db_restore_prepare   [nc/routes/settings.py]
   272  GET              /api/db/summary                                  api_db_summary   [nc/routes/settings.py]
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
   291  GET              /api/private_lives                               api_private_lives   [nc/routes/trackings.py]
   312  POST             /api/private_lives                               api_private_lives_setzen   [nc/routes/trackings.py]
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
   627  POST             /api/schedule/add                                api_schedule_add   [nc/routes/settings.py]
   615  GET              /api/schedule/list                               api_schedule_list   [nc/routes/settings.py]
   651  POST             /api/schedule/remove                             api_schedule_remove   [nc/routes/settings.py]
    67  POST             /api/scheduler/add                               api_scheduler_add   [nc/routes/scheduler.py]
    88  POST             /api/scheduler/delete                            api_scheduler_delete   [nc/routes/scheduler.py]
    54  GET              /api/scheduler/list                              api_scheduler_list   [nc/routes/scheduler.py]
   104  POST             /api/scheduler/toggle                            api_scheduler_toggle   [nc/routes/scheduler.py]
   358  GET              /api/search                                      api_search   [nc/routes/auskunft.py]
    96  GET              /api/selftest                                    api_selftest   [nc/routes/selbsttest.py]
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
   246  GET              /api/trackings                                   api_trackings   [nc/routes/trackings.py]
   515  POST             /api/trackings/<int:tid>/collection              api_tracking_collection   [nc/routes/trackings.py]
   544  POST             /api/trackings/<int:tid>/max-duration            api_tracking_max_duration   [nc/routes/trackings.py]
   462  GET/POST         /api/trackings/<int:tid>/priority                api_tracking_priority   [nc/routes/trackings.py]
   477  POST             /api/trackings/<int:tid>/quick-restart           api_tracking_quick_restart   [nc/routes/trackings.py]
   573  GET              /api/trackings/<int:tid>/settings                api_tracking_settings   [nc/routes/trackings.py]
   448  GET/POST/DELETE  /api/trackings/<int:tid>/tags                    api_tracking_tags   [nc/routes/trackings.py]
   323  POST             /api/trackings/<int:tracking_id>/notes           api_tracking_notes   [nc/routes/trackings.py]
   368  POST             /api/trackings/<int:tracking_id>/pause           api_tracking_pause   [nc/routes/trackings.py]
   392  POST             /api/trackings/<int:tracking_id>/recheck         api_tracking_recheck   [nc/routes/trackings.py]
   379  POST             /api/trackings/<int:tracking_id>/resume          api_tracking_resume   [nc/routes/trackings.py]
   173  POST             /api/trackings/bulk                              api_trackings_bulk   [nc/routes/trackings.py]
   337  GET              /api/trackings/export                            api_trackings_export   [nc/routes/trackings.py]
   142  GET              /api/trackings/groups                            api_trackings_groups   [nc/routes/trackings.py]
   429  GET              /api/trackings/tags-map                          api_trackings_tags_map   [nc/routes/trackings.py]
   486  GET              /api/trackings/watchlist-export                  api_watchlist_export   [nc/routes/trackings.py]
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
  2942  /about                  Ueber diesen Bot
  1328  /ai                     
  2942  /aireset                KI-Kontext zuruecksetzen
  1826  /ask                    
  1461  /assign_role            
  1528  /ban                    
  2900  /botstats               
  2942  /brain                  Brain-Lage: Regeln, Agenten, Empfehlungen
  2942  /bulkadd                Mehrere User auf einmal tracken · a b c
  2942  /cleanup                Alte Aufnahmen aufraeumen
  2192  /clearwarns             
  2857  /clip                   
  2842  /clipoftheweek          
  1977  /clips                  
  2942  /cookies                Cookie-Status — mit 'holen' selbst beziehen · [holen]
  1402  /create_category        
  1355  /create_channel         
  1446  /create_group           
  1417  /create_role            
  1379  /create_voice           
  1700  /daily                  
  2942  /diag                   Vollstaendige Diagnose
  2942  /einnahmen              Einnahmen und Spenden
  1865  /event                  
  1906  /events                 
  2046  /follow                 
  2026  /help                   
  1511  /kick                   
  1672  /leaderboard            
  2942  /live                   Live-Status sofort pruefen · @user
  1963  /livenow                
  2942  /logs                   Letzte Fehler aus dem Log
  2942  /pause                  Tracking pausieren · @user
  2000  /post_test              
  1784  /profile                
  1563  /purge                  
  2942  /quelle                 Stream-Quellen eines Live-Nutzers messen (alle Wege, ffprobe
  2942  /quota                  Speicher-Quota
  1659  /rank                   
  1950  /recstatus              
  1475  /remove_role            
  2942  /report                 Azrael-Sentinel-Wochenreport
  1341  /restream_status        
  2942  /resume                 Tracking fortsetzen · @user
  1489  /set_channel_perms      
  1623  /setup_community        
  1640  /setup_targets          
  1936  /spenden                
  2087  /stats                  
  1299  /status                 
  2942  /stoprec                Laufende Aufnahme sauber beenden · @user
  2223  /streaminfo             
  2942  /suche                  In allen Aufnahmen suchen: Gesagtes, Chat, Notizen · ‹worte›
  2942  /summary                Tageszusammenfassung
  2942  /sysres                 System-Ressourcen
  2942  /teststream             Recorder-Selbsttest · @user
  2942  /tiktok                 Profil-Analyse eines TikTok-Accounts · ‹name›
  1542  /timeout                
  2114  /topstreamers           
  2942  /topusers               Top-Streamer nach Aufnahmen
  1199  /track                  
  2942  /track_exact            Exakten Usernamen tracken (ohne Korrektur) · ‹name›
  1312  /tracklist              
  2062  /unfollow               
  2942  /unpause                Auto-pausierte Quelle wieder aktivieren · @user
  1252  /untrack                
  2137  /warn                   
  2172  /warnings               
```

## Discord-Events in discordbot.py (4)

```
  3046  on_member_join
  3003  on_message
  2963  on_raw_reaction_add
  3083  on_ready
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
  2335-2386   _award_xp
  1577-1593   _bereiche_bericht
   572-583    _clip_kopieren
  2554-2583   _clip_week_leader
  2607-2618   _clipoftheweek_loop
   683-736    _clips_einsortieren
  3202-3266   _community_events_loop
   374-383    _dc_abbruch_melden
  2305-2311   _dc_bereit
  2262-2284   _dc_client
   357-371    _dc_fehlerart
  2287-2296   _dc_offen
  2314-2326   _dc_warten
  3305-3331   _disc_automod_check
   490-495    _disc_sprache_setzen
  2389-2437   _discord_ai_automod
   908-950    _discord_automod
  2440-2460   _discord_azrael_reply
  2758-3159   _discord_run_once
   264-341    _discord_start
  1040-1053   _eingabe_satz
   386-440    _ensure_discord_invite
  3165-3199   _ensure_error_channel
   519-532    _ensure_rank_roles
  1162-1176   _ensure_team_roles
  3269-3299   _error_channel_loop
   967-981    _follow_erlaubt
   626-630    _getrackte_nutzer
   960-964    _guard
   841-905    _handle_voice_ai
   498-516    _is_admin
   598-623    _link_video
  2506-2514   _liveboard_loop
   984-986    _name_ungueltig
  1056-1090   _on_level_up
   764-765    _par_chat_id
  2586-2604   _post_clip_of_week
  2517-2535   _post_weekly_digest
   535-561    _provision_base_channels
  1005-1025   _rang_pruefen
   989-1002   _rang_satz
  1942-2034   _reg_betrieb
  1596-1689   _reg_community_setup
  1692-1773   _reg_daily_profil
  1857-1929   _reg_events
  2037-2076   _reg_folgen
  1819-1854   _reg_frage
  1286-1343   _reg_info
  1503-1574   _reg_moderation
  1776-1816   _reg_profil
  1437-1500   _reg_rollen
  1346-1434   _reg_server
  1932-1939   _reg_spenden
  2079-2125   _reg_streamer
  2209-2259   _reg_system
  1190-1283   _reg_tracking
  2128-2206   _reg_verwarnungen
  1125-1159   _run_tg_handler
   827-838    _shim_chat_id
  2716-2745   _stern_an_telegram
  2748-2755   _stern_anspruch_zurueck
  2621-2713   _stern_highlight
   181-243    _uebernehmen
   586-595    _umzugsmarken
  2469-2503   _update_liveboard
  1028-1037   _vergabe_pruefen
   813-824    _voice_dauer
   784-791    _voice_max_s
   794-810    _voice_zulassen
  2538-2551   _weekly_digest_loop
   564-569    _ziel_guild
   633-680    _ziele_abgleichen
   745-761    _ziele_sync_loop
   739-742    _ziele_takt_min
   246-249    starte
```

## Top-Level-Symbole in bot.py (713 Funktionen, 4 Klassen)

```
 29039-29061  _abbruch_datenbank_unlesbar
 11441-11444  _ablauf_aus_cmd
  3062-3063   _abo_key
  3083-3101   _abo_probe_dump
 29301-29317  _abschied_wachen
 29320-29338  _abschluss
 29182-29219  _absturz_reste_sichern
 18982-18991  _ad_allowlist
 20012-20018  _agent_for
 20021-20037  _ai_telemetry
 20667-20685  _alert
 24409-24452  _alert_monitor_loop
 21413-21470  _alte_beilagen_einsammeln
  3163-3166   _angemeldet
  9555-9573   _anmeldung_pruefen
 24860-24922  _announce_loop
  4133-4143   _anthropic_key
  4146-4148   _anthropic_model
 11982-11985  _arg_int
  3054-3059   _as_dict
 28703-28712  _async_exc_handler
 20890-20912  _audio_tap_cmd
 21982-22041  _audio_tap_melden
 20926-20950  _audio_tap_sammler
 25199-25248  _aufnahme_an_server
 11273-11315  _aufnahme_beim_stopp_sichern
 21355-21376  _aufnahme_chat_ausklang
 21336-21352  _aufnahme_chat_beginnen
 21498-21519  _aufnahme_chat_dienst
 21723-21795  _aufnahme_chat_einarbeiten
 21331-21333  _aufnahme_chat_modus
 21522-21571  _aufnahme_chat_nachtrag
 21379-21410  _aufnahme_chat_vormerken
 21489-21495  _aufnahme_chat_wecken
 11434-11438  _aufnahme_datei
 27814-27816  _aufnahme_deckel
 21574-21600  _aufnahme_fertigmachen
 25109-25182  _aufnahme_nach_discord
  1778-1799   _aufnahme_nachbereiten
 11318-11336  _aufnahme_platz_frei
 11348-11431  _aufnahme_stall_waechter
 11447-11491  _aufnahme_uebergeben
 11178-11232  _aufnahme_verteilen
 24832-24857  _aufnahmefenster_loop
 29148-29179  _aufnahmen_abschliessen
 29064-29127  _aufraeumen
 18967-18979  _aussprechen
 12274-12343  _auth_cookie
 12228-12270  _auth_guard
  2299-2304   _auto_on
 22730-22756  _auto_restream_loop
 16070-16103  _avatar_figur_anwenden
 15669-15682  _avatar_figur_melden
 16032-16067  _avatar_figur_tauschen
 15624-15666  _avatar_frames_laden
 15685-15723  _avatar_mund_laden
 15726-15742  _avatar_mundlage
  1347-1364   _avatar_pfade
 15745-15759  _avatar_satz_fehlt
 15837-15850  _avatar_satz_holen
 15827-15834  _avatar_satz_kennung
 15762-15824  _avatar_satz_laden
 26132-26135  _azrael_angesprochen
 19017-19030  _azrael_brain_kontext
 26300-26320  _azrael_broadcast_reply
 26083-26114  _azrael_chat_reply
 26055-26080  _azrael_chat_should_reply
 26213-26215  _azrael_gate_cfg
  4689-4705   _azrael_ki
 20040-20054  _azrael_live_state
  4708-4731   _azrael_lokal
 23847-23861  _azrael_overlay_state
 20096-20104  _azrael_persona_kern
 20573-20630  _azrael_proactive_loop
 26117-26129  _azrael_quote
 19867-19906  _azrael_reaction_to_chats
 26218-26225  _azrael_reply_all_chats
  4734-4749   _azrael_schweigt_melden
 26042-26052  _azrael_self_names
 26296-26297  _azrael_send_to
 15585-15621  _azrael_spricht
 16232-16245  _azrael_stimme_stumm
 20060-20093  _azrael_system
 24534-24537  _backup_active
 24615-24628  _backup_loop
  6106-6129   _betreiber_pruefen
 27907-27911  _betrieb
 28776-28785  _brain_crowdsec_snap
 28944-28947  _brain_db_health
 27105-27145  _brain_fragen
 24330-24339  _brain_growth_loop
 12683-12710  _brain_growth_snapshot
  2970-3004   _brain_hint_delay
 28848-28883  _brain_moderation_snap
  7394-7422   _brain_notify
 28950-28972  _brain_recording_snap
 28788-28845  _brain_restream_health
 28975-28988  _brain_tiktok_status_snap
 13537-13558  _browser_push
 15213-15222  _bruecke_leinwand
 16313-16317  _build_restream_cmd
  6132-6159   _can_stop_tracking
  2410-2432   _capture_set_cookies
 14186-14189  _cfg_get
 14192-14194  _cfg_set
 23506-23545  _channel_set_all
 26155-26158  _chat_antworten
 26138-26152  _chat_azrael
 14629-14632  _chat_connected
 14635-14651  _chat_disconnected
 21483-21486  _chat_einarbeiten_async
 20302-20322  _chat_hype
 10628-10658  _chat_is_forum
 26177-26207  _chat_ki_einstufen
 21297-21325  _chat_listener_abbauen
 20325-20337  _chat_meme_pruefen
 10841-10876  _chat_migriert
 10879-10880  _chat_migriert_async
 14665-14667  _chat_sanitize
 26255-26287  _chat_senden
 26290-26293  _chat_senden_ok
 14614-14626  _chat_stat
  4561-4573   _check_ai_models_sync
 12878-12921  _classify_pool_anonymity
   965-987    _claude_chat_sync_metered
 12027-12033  _client_ip
 25681-25695  _clip_chat_ass
 25006-25052  _clip_prune
 25055-25065  _clip_recfile_for
 25587-25669  _clip_schneiden
 25698-25704  _clip_should_velocity
 25251-25337  _clip_to_discord
 21684-21689  _clips_abwarten
  4343-4352   _close_ai_session
 26351-26360  _cohost_broadcast
 26336-26337  _cohost_cfg
 26388-26400  _cohost_fire_highlight
 26340-26348  _cohost_gate
 26363-26385  _cohost_highlight
  7809-7870   _cookie_alarm_loop
  2500-2501   _cookie_autofetch_info
  2484-2488   _cookie_autorefresh_info
 28373-28395  _cookie_bezug_loop
 28398-28423  _cookie_bezug_runde
  2387-2391   _cookie_header
 12036-12041  _cookie_sicher
  2513-2527   _cookies_selbst_holen
  4839-4841   _create_index_safe
  7712-7722   _daily_summary_loop
  3643-3668   _darf_ytdlp_nachschlagen
 13705-13726  _dashboard_adresse
 12056-12060  _dashboard_hostnamen
  1670-1700   _dashboard_trackings_umziehen
 25672-25678  _datei_weg
 24383-24406  _db_maintenance_loop
  7610-7657   _db_vacuum_loop
 13729-13738  _deck_intern_url
  1977-1988   _diag_path_owner
 20392-20437  _director_finalize
 21972-21979  _director_for
 20341-20389  _director_mark
 25489-25492  _disc_state_get
 25495-25510  _disc_state_set
 25185-25196  _discord_aufnahme_gilden
 24311-24320  _discord_bot_starten
 24274-24285  _discord_einladung_merken
 24323-24327  _discord_invite
 24288-24308  _discord_kontext
 25450-25486  _discord_live_thread
 20633-20639  _discord_notify
 24246-24271  _discord_ops_alert
 25348-25446  _discord_post_user
 24925-24931  _discord_stop
  7725-7806   _disk_alarm_loop
 28244-28295  _disk_autoclean
 28559-28572  _disk_guard_loop
 15564-15571  _drossel_hoeher
 15560-15561  _drossel_stufe
 15574-15582  _drossel_zuruecksetzen
 13907-13909  _dump_all_threads
 27914-27928  _einstellungen_startzeile
  9660-9671   _ende_belegt
  2559-2640   _ensure_cookie_file_netscape
 10729-10732  _ensure_notify_topic
 13028-13065  _ensure_proxy_ready
 10668-10691  _ensure_topic
   802-804    _env_int
   807-809    _env_int_range
 20658-20664  _event_webhook
 14412-14425  _evolution_loop
  6901-6935   _extract_file_payload
  1652-1667   _fanout_ziele
 29341-29406  _fatal_vom_botteil
 27819-27834  _fd_grenze_anheben
  5564-5574   _fehler_text
 11973-11979  _feld_falsch_handler
 12777-12795  _fetch_proxy_list
 21266-21294  _fetch_tiktok_room_id
   889-892    _ff_cmd
 21697-21720  _ffprobe_masse
 15488-15504  _fifo_schreiber_wecken
 15276-15281  _find_chromium
  4054-4056   _find_external_recorder
  2703-2705   _find_stream_urls
 14235-14260  _fire_webhooks
  8900-8910   _fork_safe
   998-1011   _freeai_chat_sync_metered
  8053-8058   _fundclip_in_den_chat
  8033-8050   _fundclip_knopf
  8023-8030   _fundclip_senden
 19923-19930  _gesprochen_notieren
  4331-4340   _get_ai_session
  8727-8768   _get_live_info
  3483-3490   _get_resolve_semaphore
  9795-10229  _handle_single_tracking
 28028-28030  _hb
 28033-28050  _hb_while
 23020-23031  _healthz_fuer_aufrufer
 28074-28102  _heap_zurueckgeben
 12347-12364  _herkunft_guard
 14679-14681  _highlight_cfg
 14684-14713  _highlight_observe
 13741-13751  _htmlov_basis_url
 15348-15356  _htmlov_bild_schreiben
 15317-15345  _htmlov_dauerbrowser
 15296-15314  _htmlov_screenshot_cmd
 15284-15293  _htmlov_url
 20952-20962  _httpx_proxy
 14268-14280  _in_quiet_hours
 29003-29017  _init_db_oder_abbruch
 30014-30045  _install_fast_eventloop
 13912-13928  _install_faulthandler
 22776-22785  _intel_ensure_schema
 22864-22895  _intel_index_loop
 22797-22814  _intel_index_one
 22830-22861  _intel_index_runde
 22788-22794  _intel_semantic
  6084-6104   _is_authorized
  9267-9288   _is_dead
  2199-2206   _is_process_running
  7424-7431   _is_quiet_hours
  1500-1509   _is_upload_window
  5376-5391   _iso
 12044-12053  _ist_lokal
 26232-26233  _ist_orakel_befehl
 11956-11969  _json_error_handler
  6358-6369   _kein_handle_text
  4405-4424   _ki_nach_deckwahl
  4482-4491   _ki_rueckfall_melden
  9142-9149   _kick_cluster_gefunden
  9077-9139   _kick_cluster_weiter
  7473-7515   _kick_follower_count
  7457-7460   _kick_slug
  9047-9074   _kick_ws_pause
 28991-29000  _kickmod_boot
 12413-12430  _koerper_guard
 23741-23752  _kokoro_melden
 23755-23769  _kokoro_sagen
  9576-9597   _konten_pflegen
  3192-3212   _konto_fragen
  9600-9612   _konto_suchen
  9615-9643   _konto_umgezogen
  6345-6355   _kontolage_nachsehen
 28339-28342  _lagebild_discord_aufnahme
 28352-28356  _lagebild_kick_chat
 28345-28349  _lagebild_overlay
 28359-28361  _lagebild_spendenziel
 28326-28336  _lagebild_upload
 14297-14299  _latest_popularity
  2133-2142   _laufstand
 28514-28556  _laufstand_loop
 27951-27990  _leistung_erheben
 22478-22492  _leitungswacht_loop
  8614-8641   _link_video_senden
  9503-9514   _live_check_frist_melden
  9742-9772   _live_ende_global
 10781-10784  _live_melden
 10787-10810  _live_meldung_zustellen
  3117-3132   _live_ohne_stream
 22385-22434  _live_react_loop
 22044-22368  _live_react_worker
  9521-9539   _live_sammel_loop
  9542-9552   _live_sammeln
  9674-9677   _live_seit
  9775-9792   _live_sitzung_fortsetzen
  3890-4016   _live_status_aufloesen
 19909-19920  _live_transcript_push
 22370-22383  _live_users
 20498-20570  _living_title_loop
 24540-24612  _local_backup_scan
  5290-5319   _lock_update
 11929-11952  _log_5xx
 27993-28025  _log_schleuse_pruefen
   879-886    _log_sicher
 16325-16337  _looks_like_codec_err
 16320-16322  _looks_like_source_expired
  8986-8995   _loop_erholt
  8952-8983   _loop_fehler
 13931-13940  _loop_heartbeat
 27725-27758  _loop_lag_monitor
 27772-27792  _loop_stockung_melden
 27795-27805  _loop_takt_starten
 13943-14016  _loop_watchdog_thread
 19803-19820  _loyalty_add
 19794-19800  _loyalty_get
 19823-19831  _loyalty_top
  5675-5694   _manual_status
  5758-5770   _manuell_fortsetzen
  5704-5707   _manuell_gesperrt
  5710-5755   _manuell_uebergeben
  9290-9291   _mark_dead
 13248-13264  _marketing_loop
 26236-26252  _maybe_handle_command
 28658-28682  _maybe_hype_clip
 24975-25003  _meme_klassifizieren
 21603-21605  _meme_reel_an
 21608-21681  _meme_zusammenschnitt
  4826-4831   _migrate_columns
 26164-26174  _mod_gescheitert
 26465-26476  _mod_is_exempt
 29020-29036  _mod_schalter_laden
 26479-26484  _mod_warn_first
 14454-14473  _modlog
 14437-14451  _modlog_schreiben
  1150-1152   _multistream_targets
 29222-29262  _nachlauf_nachholen
  1606-1607   _nachlauf_pfad
  1610-1619   _nachlauf_vermerk
  3671-3707   _nachschlag_ytdlp
  8913-8914   _nc_create_subprocess_exec
  8917-8918   _nc_create_subprocess_shell
 27199-27208  _neustart_hinweis
 13362-13379  _news_loop
 14496-14498  _normalize_ingest
  2901-2918   _note_check_duration
 10723-10726  _notify_topic_name
  4427-4432   _nur_free
  4435-4439   _nur_free_sync
  4442-4479   _nur_lokal_sync
  9714-9719   _nur_melden
  3108-3114   _offline_ergebnis
 11550-11572  _offline_melden
  9731-9739   _offline_text
  3710-3733   _ohne_url_melden
 19945-19953  _oracle_memories
 20252-20286  _oracle_memorize
 19956-19969  _oracle_persona
 19938-19942  _oracle_recent_text
 14911-14912  _ov_atomic_write
 14902-14904  _ov_bar
 18904-18916  _ov_clip_text
 14907-14908  _ov_oneline
 15001-15062  _overlay_kanalweit
 23896-23957  _overlay_push
 15230-15273  _overlay_render_size
 15065-15092  _overlay_sendebild_schreiben
 14565-14569  _overlay_session_reset
 23863-23865  _overlay_src_ok
 14921-14933  _overlay_takt
 18997-19014  _own_invites
 20749-20764  _parakeet_melden
 15225-15227  _parse_size
 16297-16306  _pause_avatar_feeder
  8251-8284   _pause_resume_cmd
 15853-15857  _pause_ruht
  2438-2482   _persist_refreshed_cookies
  2341-2373   _pick_checked_pull_proxy
 12110-12125  _pin_auth_value
 12217-12218  _pin_clear_fail
 12181-12184  _pin_global_gesperrt
 12131-12142  _pin_hmac_schluessel
 12187-12194  _pin_locked
 12197-12214  _pin_note_fail
 12145-12169  _pin_ok
 23643-23668  _piper_pick_model
 23772-23841  _piper_say
 14197-14232  _post_json_threaded
  9680-9683   _privat_aufnehmen
  9722-9728   _privat_text
  9703-9711   _private_laden
  9689-9700   _private_sichern
 15192-15210  _probe_video_size
  2227-2244   _proc_is_recorder
  7675-7686   _protokoll_loop
  7660-7672   _protokolle_kuerzen
 12997-13025  _proxy_pool_refresh_loop
  2307-2338   _proxy_report_recording
 10368-10454  _pruef_runde
 10327-10365  _pruefstand_melden
 27858-27869  _pruefung_verworfen
 13897-13899  _prune_stall_dumps
  2504-2510   _pull_proxy_still
 20643-20655  _push_notify
 12433-12435  _pwa_dir
 12846-12863  _quick_validate_proxy
 14263-14265  _quiet_hours_config
 12376-12409  _rate_guard
  3875-3883   _raum_statt_konto
  3135-3160   _raumsperre_fragen
 19764-19770  _react_warn
  8815-8854   _reap_proc
 12063-12079  _rebinding_melden
 11108-11175  _rec_auto_abschalten
 11055-11105  _rec_frueh_getrennt
 10920-11000  _rec_kategorie_melden
 11003-11052  _rec_totstreak_fortschreiben
  2941-2963   _record_check_outcome
   874-876    _redact_stream_urls
 12924-12994  _refresh_proxy_pool
  2748-2808   _resolve_via_html
  3363-3460   _resolve_via_webcast_api_v2
  3528-3619   _resolve_via_ytdlp
 25770-25863  _resolve_youtube_ingest
  2714-2735   _resolver_stumm
  7208-7237   _reste_entfernen
 14548-14559  _restream_active_sources
 15860-16016  _restream_avatar_feeder_start
 16019-16029  _restream_avatar_feeder_stop
 21798-21936  _restream_chat_guardian
 14716-14810  _restream_chat_push
 14887-14897  _restream_chat_push_async
 15507-15524  _restream_chatbild_start
 28886-28941  _restream_durchreicher
 16279-16294  _restream_fueller_cmd
 15359-15485  _restream_html_overlay_start
 15527-15547  _restream_html_overlay_stop
 22714-22727  _restream_liste_abgleichen
 14507-14530  _restream_overlay_files
 22437-22472  _restream_platform_state
 22665-22708  _restream_resume_after_restart
 14841-14858  _restream_soll_schreiben
 14861-14884  _restream_status_schreiben
 16155-16229  _restream_tts_enqueue_wav
 15138-15186  _restream_tts_feeder
 15135-15136  _restream_tts_fifo_path
 16106-16137  _restream_tts_start
 16139-16153  _restream_tts_stop
 22495-22662  _restream_verify_loop
 24505-24517  _retention_loop
 24499-24502  _retention_scan
  3065-3067   _room_is_abo
  6938-7097   _run_ai_call
 14039-14052  _run_async_from_flask
 30003-30011  _run_selfcheck_and_exit
 24520-24531  _s3_client
  9323-9376   _safe_send
  9400-9462   _safe_send_eins
  5638-5654   _sample_net_throughput
 29983-30000  _sc_bericht
 29924-29980  _sc_dienste
 29831-29921  _sc_ki_und_stimme
 29782-29828  _sc_umgebung
  3007-3040   _schedule_next_check
 24455-24496  _scheduler_loop
  4834-4836   _schema_pk
 14072-14077  _scraper_session
 13434-13474  _sec_headers
  2698-2700   _select_stream_from_data_section
 29686-29779  _selfcheck
 10735-10769  _send_live_notice
 14055-14069  _sendeverbot
  1523-1527   _should_defer_upload
 25068-25106  _shrink_for_discord
 12438-12471  _sicheres_ziel
 24342-24380  _sicherheits_erinnerung_loop
  3180-3189   _sicht_klaeren
 28579-28596  _sign_health_check
 28599-28618  _sign_health_loop
  5394-5424   _sitzung_bestimmen
 23000-23013  _sparen_lage
  8930-8941   _spawn
 30438-30468  _spawn_from_flask
 27872-27878  _speicher_maps
 27881-27896  _speicher_pflegen
  3169-3177   _sperre_merken
  5364-5373   _staffel_eintragen
 11494-11525  _staffel_waechter
 29265-29285  _start_aufraeumen
 20964-21263  _start_chat_listener
 27837-27855  _start_gesperrt
 14019-14036  _start_loop_watchdog
 13310-13359  _stats_loop
 13289-13292  _stats_output_path
 13295-13307  _stats_write
 23728-23738  _stimme_laenge
 23680-23694  _stimme_saubern
 23701-23725  _stimme_schon_gesagt
 29130-29145  _stopp_einleiten
 10308-10324  _storage_cleanup_loop
 28638-28645  _story_for
  4078-4084   _stream_url_expiry
  4086-4091   _stream_url_ttl
 11528-11547  _stream_vorbei
 18949-18956  _streamer_persona_get
 24637-24797  _system_backup
 24806-24829  _system_backup_loop
  7689-7709   _taeglich
 13857-13875  _task_auf_bot_schleife
 27373-27389  _telegram_befehlsmenue
  8998-9044   _telegram_polling_fehler
 27405-27440  _telegram_starten
  1622-1649   _telegram_ziele
 12798-12837  _test_proxy
 13220-13236  _testpush_resolve_live
 21692-21694  _text_schreiben
  9386-9397   _tg_abgelehnt_melden
  8581-8589   _tg_botname
  9379-9383   _tg_html_modus
  8539-8578   _tg_ki_dialog
 10828-10838  _tg_migriert_laden
 10824-10825  _tg_migriert_pfad
  9293-9315   _tg_sprache_setzen
 10597-10607  _tg_topics_load_into_mem
 10594-10595  _tg_topics_path
 10609-10616  _tg_topics_save
  9646-9657   _thema_umbenennen
  3339-3356   _tiktok_holen
  3359-3360   _tiktok_umleitung
 20443-20471  _titel_setzen
 20474-20495  _titel_verteilen
 12082-12092  _token_ok
 10694-10710  _topic_anlegen
 10619-10626  _topic_forget
  6471-6490   _track_name_pruefen
 14283-14294  _tracking_max_duration
  5104-5118   _tracking_remove_cleanup
  5135-5147   _tracking_resume_cleanup
  2035-2058   _try_attach_file_handler
 23670-23678  _tts_cleanup
 28298-28318  _tunnel_lage
 28459-28511  _tunnel_wacht_loop
 23171-23222  _twitch_channel_status
 26570-26624  _twitch_chat_loop
 25516-25529  _twitch_clip_versuchen
 26535-26551  _twitch_ereignis
 26411-26457  _twitch_eventsub_loop
 26518-26532  _twitch_kanal
 26554-26567  _twitch_lesen
 26506-26515  _twitch_zugang
 27211-27251  _update_lauf
 27194-27196  _update_neustart
  1585-1603   _upload_nach_neustart
  1753-1775   _upload_queue_abarbeiten
  1559-1583   _upload_queue_add
  1718-1726   _upload_queue_count
  1802-1846   _upload_queue_eintrag
  1529-1533   _upload_queue_load
  1849-1882   _upload_queue_nachher
  1519-1521   _upload_queue_path
  1703-1707   _upload_queue_remove
  1553-1557   _upload_queue_save
  1536-1551   _upload_queue_schreibbar
  1710-1716   _upload_queue_update
 11235-11270  _upload_rest_sichern
  1728-1750   _upload_window_loop
  8788-8795   _uptime_s
 14484-14493  _url_host
  3736-3827   _url_nachschlag
   958-962    _usage_record_claude
  8003-8007   _userinfo_antwort
  8010-8020   _userinfo_wissen
 28751-28773  _v37_pause_source
 28715-28725  _v37_restream_restart
 28728-28748  _v37_unpause_source
  9216-9260   _verbindung_verloren
  7555-7599   _viewer_sample_loop
  5427-5441   _volltext_ablegen
 12221-12224  _wants_html
  8798-8812   _warn_empty_env
 28105-28230  _watchdog_loop
 26014-26022  _wchat_thank_ok
  3257-3336   _webcast_holen
 28426-28456  _werkzeug_wacht_loop
 20690-20728  _whisper_get_model
  8889-8897   _whisper_native_section
 19751-19757  _whisper_pool
 20854-20888  _whisper_segments
 20730-20746  _whisper_stumm
 20767-20851  _whisper_transcribe
  3215-3248   _wirklich_offline
 14974-14998  _write_restream_overlay
 14936-14971  _write_restream_overlay_async
 26783-26828  _youtube_api_chat_loop
 23225-23319  _youtube_api_status
 23322-23394  _youtube_channel_status
 26831-26985  _youtube_chat_loop
 25532-25557  _youtube_clip_versuchen
 25869-25882  _youtube_restream_autoconfig
 25885-25909  _youtube_restream_autoconfig_inner
 25979-26011  _youtube_send
 23462-23503  _youtube_set_channel
 25912-25946  _yt_access_token
 25738-25767  _yt_api_get
 26691-26713  _yt_api_nachricht
 26669-26688  _yt_bezahlt
 26719-26780  _yt_chat_lesen
 25949-25967  _yt_live_chat_id
 26651-26653  _yt_loeschen
 26627-26638  _yt_moderieren
 26659-26666  _yt_seit
 25975-25976  _yt_sendrate_cfg
 26641-26648  _yt_timeout
  3507-3508   _ytdlp_detect_available
  3523-3525   _ytdlp_einzeln
  3510-3521   _ytdlp_note_result
 13902-13904  _zombie_child_count
  7518-7552   _zuschauer_holen
 27931-27948  _zustand_kennzahlen
  8661-8685   about
  5017-5021   add_ai_log_entry
  5449-5546   add_recording
  5073-5096   add_tracking
  7100-7133   ai
  4582-4681   ai_chat
  4781-4791   ai_history_append
  4793-4798   ai_history_clear
  4770-4779   ai_history_load
  4755-4768   ai_rate_limit_check
  7162-7170   aireset
 20107-20137  azrael_chat
 26990-27093  brain_cmd
  4094-4099   build_recording_cmd
  5099-5102   bulk_add_trackings
  7873-7937   bulkadd
 10457-10577  check_all_trackings
  5150-5162   claim_live_transition
 19033-19683  class KickModerator
 16340-18784  class RestreamManager
  5322-5323   class _AufnahmeLockVerloren
  9152-9213   class _KickClusterSuche
 13108-13150  classify_proxy_anonymity
  7240-7300   cleanup
  6025-6031   cleanup_old_recordings
  5347-5362   clear_recording
 25560-25584  clip_moment
  8121-8202   cookies_cmd
  8205-8248   cookies_datei_cmd
  5064-5070   count_trackings_for_chat
  5002-5015   decide_preferred_recorder
  6596-6743   diag
 27254-27316  einnahmen_cmd
  4963-4979   finish_recording_attempt
  5123-5125   get_all_active_trackings
  5548-5551   get_all_recordings
  4941-4944   get_archive_entry
  2544-2549   get_cookie_health
  5618-5624   get_event_log
  4986-5000   get_last_recording_attempt
  3830-3872   get_live_status
  5629-5632   get_priority_poll_interval
  4981-4984   get_recent_recording_attempts
  5553-5556   get_recording_by_id
  4271-4300   get_redis
  6019-6023   get_storage_stats
  5668-5670   get_tiktok_status_distribution
  5164-5173   get_tracking_state
  5120-5121   get_trackings_for_group
 11575-11895  handle_recording_finished
 27365-27370  hilfe_cmd
  4849-4914   init_db
  6296-6343   live
  9465-9495   live_check_worker
  4355-4402   llm_chat
  4512-4553   llm_chat_sync
  4497-4509   llm_list_models
  5577-5610   log_event
  2161-2194   log_recording_failure
  8398-8455   logs_cmd
 29409-29676  main
  7136-7159   on_ai_media
  8532-8536   on_ai_reply
  8644-8658   on_azrael_mention
  8690-8722   on_callback
 10883-10901  on_chat_migration
  8598-8611   on_link_video
  7993-8000   on_userinfo_auswahl
 20143-20249  oracle_handle
  8287-8290   pause_tracking
  6074-6079   profile_keyboard
  6249-6293   quelle
  8349-8395   quota
 10231-10305  reaper_loop
  5664-5666   record_tiktok_status
  7175-7205   recstatus
  4302-4310   redis_get_json
  4313-4319   redis_set_json
 27392-27402  report_cmd
 13153-13155  report_proxy_result
  2811-2853   resolve_tiktok_live_stream
  8293-8296   resume_tracking
 27443-27705  run_bot
 13754-13848  run_flask
  5024-5030   save_tiktok_check
  5326-5345   set_recording_file
  5128-5132   set_tracking_paused
 27350-27362  spenden_cmd
 10907-10918  split_and_send_video
  6164-6206   start
  4947-4961   start_recording_attempt
  7303-7341   stats
  5942-5996   stop_manual_recording
  8299-8346   stoprec
  7940-7971   suche_cmd
  7442-7450   summary_cmd
  8458-8529   sysres
  6745-6889   teststream
  6208-6244   tiktok
  8061-8118   topusers
  6404-6468   track
  6372-6401   track_exact
  6522-6594   tracklist
  5773-5940   trigger_manual_recording
  5252-5287   try_acquire_recording_lock
 27319-27347  unpause_cmd
  6492-6520   untrack
 27148-27191  update_cmd
  7974-7990   userinfo_cmd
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
aufnahmefenster.py     dran, eintrag, lage, offen, uebersicht, umbenennen, versorgt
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
liveabfrage.py         aus_seite, auskunft, beendet, class Takt, deuten, ende_merken, gedrosselt, grund, konto_nachsehen, kontolage_merken, lebende, lebt, lebt_merken, lesen, merken, nachschlag_zwecklos, neuer_name, profil_lage, raeume, raum_fragen, raumende, raumende_holen, sammeln, sendet_merken, stand, vergessen, zeilen, zu_pruefen
livecache.py           aufraeumen, aufraeumen_faellig, dauer, einflug, frisch, holen, schluessel, setzen, statistik, zaehle, zaehler_zuruecksetzen
livefolge.py           beste_url, braucht_url_nachschlag, hat_stream_url, last_dehnung, live_gesehen, offline_abstand, offline_bestaetigt, poll_abstand, ruhezeit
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
raumsperre.py          art, behalten, dateizusatz, deuten, faellig, folge, konto_deuten, konto_faellig, kurz, laden, lage, merken, noch_einmal, nur_konto, nur_konto_merken, nur_zugelassene, offen, privat, privat_datei, private, sicht_merken, sicht_offen, snapshot, text, umbenennen, vergessen, verschlossen
reccmd.py              build_recording_cmd, configure
recdb.py               configure, find_recordings_by_fingerprint, get_all_checks, get_all_recordings, get_annotations_for_recording, get_bookmarked_recordings, get_manual_recordings, get_or_compute_inspect_sync, get_recent_recording_attempts, get_recording_by_id, get_recording_note, get_trash_recordings, restore_recording, soft_delete_recording, update_recording_fingerprint
recdiag.py             class RateConfig, class RateSpur, disconnect_analysis, url_refresh_stats
replygate.py           allow, default_config
resolvergrund.py       http_grund, kurz, quelle_lage, quelle_laut, text
restream_guard.py      abhilfe, class GuardConfig, class RestreamGuard, class RestreamState, class TargetState, classify
restream_stability.py  budget_after_run, budget_exhausted, class ReconnectPolicy, class StallVerdict, expired_delay, expired_is_spinning, expired_streak, is_codec_failure, looks_like_network_failure, reconnect_delay, stall_verdict
restream_targets.py    active_targets, build_output_args, configure, multistream_targets, single_output_args
restream_testpush.py   build_cmd, class GuardDecision, class ResolvedTarget, class TestPushConfig, classify_result, fingerprint, guard, resolve_target
restream_util.py       betroffene_ziele, ein_start_je_ziel, fenstergroesse, freigeben, http_url, looks_like_source_expired, normalize_ingest, slot_belegt, startend, url_host
restreamcfg.py         active_platforms, aktiv, bruecke, bruecke_luecke, bruecke_offline, chat_src_ok, dauersendung, discord_invite, enabled, fueller_ruhe, ingest, key_gesetzt, kick_channel_url, overlay, pause_avatar, pause_titel, selbstheilung, stall_timeout, verify, verify_karenz, verify_misses, verify_takt, yt_oauth_configured, ziel
restreamcmd.py         avatar_setzen, build, chat_kasten, configure, drossel_avatar_aus, drossel_bitrate, drossel_canvas, drossel_fps, drossel_preset, drossel_zusatz, fueller, quell_eingang, schriftart, x264_feinheit, zubringer
restreamgesundheit.py  blind_markieren, frische_tee_fehler, marke_setzen
restreamliste.py       abgleichen, an, ausschliessen, ausschluss_mitnehmen, zulassen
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
tgdetails.py           alter, class Blatt, dauer, geburtstag, gemeinschaft, geschaeft, in_gruppe, konto, privates, profil, rechenzentrum, sauber, zahl, zeiten
tghtml.py              class Abgelehnt, klartext, parsen, pruefen, teilen, vorbereiten
tgmarkdown.py          html_zu_md, teilen
tgprofil.py            antworten, gesehen, hilfe, nachsehen, seite_laden, seite_lesen, ziel
tiktokcheck.py         account_exists, configure
tiktokheaders.py       configure
tiktokkonto.py         angemeldet, auskunft, deuten, faellig, marke, merken
titelplan.py           abstand, class Plan, gewaehlt, wiederholen
tonspur.py             class Fehlschlag, garantie, garantie_cmd, hat_ton, hat_tonspur, ist_tonlos_fehler, nachruest_cmd, pruef_cmd, pruefen, sichern, stille_eingabe
trackingdb.py          add_tracking_tag, bulk_add_trackings, ci_key, claim_transition, configure, empfaenger, get_all_active_trackings, get_all_tags_with_counts, get_priority_poll_interval, get_state, get_tags_for_tracking, get_tracking_priority, get_trackings_for_group, konten, konto_merken, remove_tracking, remove_tracking_tag, resolve_tracked_user, set_tracking_paused, set_tracking_priority, umbenennen, von_nutzer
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
