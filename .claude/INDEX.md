# NIGHTCRAWLER — Navigationskarte

Erzeugt von `python tools/ncpatch.py map`. Nach jeder Änderung an
Routen, Slash-Commands oder Top-Level-Funktionen neu erzeugen.
Zahlen sind Zeilennummern für `ncpatch show` / `ncpatch sym`.

## Flask-Routen in bot.py (34)

```
 11737  GET              /                                                dashboard
 13255  GET              /api/abo/status                                  api_abo_status
 13236  DELETE           /api/annotations/<int:aid>                       api_annotation_delete
 12354  GET              /api/automation/status                           api_automation_status
 12376  POST             /api/automation/toggle                           api_automation_toggle
 22624  GET              /api/channel/categories                          api_channel_categories
 22630  POST             /api/channel/set                                 api_channel_set
 22473  GET              /api/channels/status                             api_channels_status
 22181  GET/DELETE       /api/clip/<fn>                                   api_clip_file
 22164  GET              /api/clips                                       api_clips
 22210  POST/DELETE      /api/clips/clear                                 api_clips_clear
 22110  GET              /api/debug/threads                               api_debug_threads
 13241  GET              /api/events                                      api_events
 12732  GET              /api/events/stream                               api_events_stream
 12591  GET              /api/health                                      api_health
 22141  POST             /api/highlights/config                           api_highlights_config
 11667  POST             /api/login                                       dashboard_login_submit
 13473  GET/POST         /api/notifications/quiet-hours                   api_quiet_hours
 12661  GET              /api/notify/status                               api_notify_status
 12672  POST             /api/notify/test                                 api_notify_test
 13309  GET              /api/proxy/heatmap                               api_proxy_heatmap
 13286  GET              /api/proxy/trend                                 api_proxy_trend
 22228  GET              /api/tts/<fn>                                    api_tts_file
 23054  GET              /api/upload_window                               api_upload_window
 12834  GET              /archive/<int:eid>/download                      archive_download
 12860  GET              /download/<int:recording_id>                     download
 12793  GET              /health                                          health
 21979  GET              /healthz                                         healthz
 11658  GET              /login                                           dashboard_login_page
 11692  GET              /logout                                          dashboard_logout
 11699  GET              /manifest.webmanifest                            pwa_manifest
 23035  GET              /overlay                                         overlay_page
 11723  GET              /pwa-icon-<variant>.png                          pwa_icon
 11709  GET              /sw.js                                           pwa_service_worker
```

## Flask-Routen in Blueprints, nc/routes/ (368)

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
    44  GET              /api/suche                                       api_suche   [nc/routes/suche.py]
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

## Top-Level-Symbole in bot.py (640 Funktionen, 4 Klassen)

```
 28209-28231  _abbruch_datenbank_unlesbar
  2990-2991   _abo_key
  3011-3029   _abo_probe_dump
 28333-28349  _abschied_wachen
 28352-28370  _abschluss
 17941-17948  _ad_allowlist
 19114-19120  _agent_for
 19123-19139  _ai_telemetry
 19782-19800  _alert
 23480-23530  _alert_monitor_loop
 20524-20581  _alte_beilagen_einsammeln
 23917-23979  _announce_loop
  3942-3952   _anthropic_key
  3955-3957   _anthropic_model
 11165-11168  _arg_int
  2982-2987   _as_dict
 27894-27903  _async_exc_handler
 20005-20027  _audio_tap_cmd
 21093-21152  _audio_tap_melden
 20041-20065  _audio_tap_sammler
 24252-24301  _aufnahme_an_server
 10549-10586  _aufnahme_beim_stopp_sichern
 20466-20487  _aufnahme_chat_ausklang
 20447-20463  _aufnahme_chat_beginnen
 20609-20630  _aufnahme_chat_dienst
 20834-20906  _aufnahme_chat_einarbeiten
 20442-20444  _aufnahme_chat_modus
 20633-20682  _aufnahme_chat_nachtrag
 20490-20521  _aufnahme_chat_vormerken
 20600-20606  _aufnahme_chat_wecken
 27010-27012  _aufnahme_deckel
 20685-20711  _aufnahme_fertigmachen
 24166-24235  _aufnahme_nach_discord
 10589-10607  _aufnahme_platz_frei
 10474-10519  _aufnahme_verteilen
 28297-28317  _aufnahmen_abschliessen
 28234-28294  _aufraeumen
 25190-25199  _auszeit_gescheitert
 11457-11526  _auth_cookie
 11411-11453  _auth_guard
  2210-2215   _auto_on
 21810-21836  _auto_restream_loop
 15214-15247  _avatar_figur_anwenden
 14813-14826  _avatar_figur_melden
 15176-15211  _avatar_figur_tauschen
 14768-14810  _avatar_frames_laden
 14829-14867  _avatar_mund_laden
 14870-14886  _avatar_mundlage
  1325-1342   _avatar_pfade
 14889-14903  _avatar_satz_fehlt
 14981-14994  _avatar_satz_holen
 14971-14978  _avatar_satz_kennung
 14906-14968  _avatar_satz_laden
 25173-25176  _azrael_angesprochen
 17991-18004  _azrael_brain_kontext
 25312-25332  _azrael_broadcast_reply
 25124-25155  _azrael_chat_reply
 25096-25121  _azrael_chat_should_reply
 25240-25242  _azrael_gate_cfg
  4488-4504   _azrael_ki
 19142-19156  _azrael_live_state
  4507-4530   _azrael_lokal
 25179-25184  _azrael_nur_lesend
 22921-22935  _azrael_overlay_state
 19198-19206  _azrael_persona_kern
 19661-19718  _azrael_proactive_loop
 25158-25170  _azrael_quote
 18952-19008  _azrael_reaction_to_chats
 25245-25252  _azrael_reply_all_chats
  4533-4548   _azrael_schweigt_melden
 25083-25093  _azrael_self_names
 25280-25309  _azrael_send_to
 14729-14765  _azrael_spricht
 15376-15389  _azrael_stimme_stumm
 19162-19195  _azrael_system
 23612-23615  _backup_active
 23693-23706  _backup_loop
  5773-5796   _betreiber_pruefen
 27099-27103  _betrieb
 27967-27976  _brain_crowdsec_snap
 28135-28138  _brain_db_health
 26295-26335  _brain_fragen
 23401-23410  _brain_growth_loop
 11866-11893  _brain_growth_snapshot
  2901-2935   _brain_hint_delay
 28039-28074  _brain_moderation_snap
  7116-7144   _brain_notify
 28141-28163  _brain_recording_snap
 27979-28036  _brain_restream_health
 28166-28179  _brain_tiktok_status_snap
 12707-12728  _browser_push
 14357-14366  _bruecke_leinwand
 15457-15461  _build_restream_cmd
  5799-5826   _can_stop_tracking
  2321-2343   _capture_set_cookies
 13339-13342  _cfg_get
 13345-13347  _cfg_set
 22581-22620  _channel_set_all
 13782-13785  _chat_connected
 13788-13804  _chat_disconnected
 20594-20597  _chat_einarbeiten_async
 19392-19412  _chat_hype
  9965-9995   _chat_is_forum
 25202-25234  _chat_ki_einstufen
 20411-20436  _chat_listener_abbauen
 19415-19427  _chat_meme_pruefen
 10137-10172  _chat_migriert
 10175-10176  _chat_migriert_async
 13818-13820  _chat_sanitize
 13767-13779  _chat_stat
  4360-4372   _check_ai_models_sync
 12061-12104  _classify_pool_anonymity
   944-966    _claude_chat_sync_metered
 11210-11216  _client_ip
 24726-24740  _clip_chat_ass
 24063-24109  _clip_prune
 24112-24122  _clip_recfile_for
 24637-24714  _clip_schneiden
 24743-24749  _clip_should_velocity
 24304-24390  _clip_to_discord
 20795-20800  _clips_abwarten
  4142-4151   _close_ai_session
 25363-25378  _cohost_broadcast
 25348-25349  _cohost_cfg
 25405-25417  _cohost_fire_highlight
 25352-25360  _cohost_gate
 25381-25402  _cohost_highlight
  7496-7557   _cookie_alarm_loop
  2411-2412   _cookie_autofetch_info
  2395-2399   _cookie_autorefresh_info
 27564-27586  _cookie_bezug_loop
 27589-27614  _cookie_bezug_runde
  2298-2302   _cookie_header
 11219-11224  _cookie_sicher
  2424-2438   _cookies_selbst_holen
  4638-4640   _create_index_safe
  7382-7409   _daily_summary_loop
  3468-3493   _darf_ytdlp_nachschlagen
 12875-12896  _dashboard_adresse
 11239-11243  _dashboard_hostnamen
  1607-1637   _dashboard_trackings_umziehen
 24717-24723  _datei_weg
 23454-23477  _db_maintenance_loop
  7332-7379   _db_vacuum_loop
 12899-12908  _deck_intern_url
 17964-17988  _detect_foreign_ad
  1888-1899   _diag_path_owner
 19482-19527  _director_finalize
 21083-21090  _director_for
 19431-19479  _director_mark
 24542-24545  _disc_state_get
 24548-24563  _disc_state_set
 24238-24249  _discord_aufnahme_gilden
 23382-23391  _discord_bot_starten
 23345-23356  _discord_einladung_merken
 23394-23398  _discord_invite
 23359-23379  _discord_kontext
 24503-24539  _discord_live_thread
 19721-19733  _discord_notify
 23317-23342  _discord_ops_alert
 24401-24499  _discord_post_user
 23982-23988  _discord_stop
  7412-7493   _disk_alarm_loop
 27435-27486  _disk_autoclean
 27750-27763  _disk_guard_loop
 14708-14715  _drossel_hoeher
 14704-14705  _drossel_stufe
 14718-14726  _drossel_zuruecksetzen
 13077-13079  _dump_all_threads
 27106-27120  _einstellungen_startzeile
  2470-2551   _ensure_cookie_file_netscape
 10066-10069  _ensure_notify_topic
 12211-12248  _ensure_proxy_ready
 10005-10028  _ensure_topic
   784-786    _env_int
   789-791    _env_int_range
 19766-19779  _event_webhook
 13565-13578  _evolution_loop
  6522-6556   _extract_file_payload
  1589-1604   _fanout_ziele
 28373-28438  _fatal_vom_botteil
 27015-27030  _fd_grenze_anheben
  5341-5351   _fehler_text
 11156-11162  _feld_falsch_handler
 11960-11978  _fetch_proxy_list
 20380-20408  _fetch_tiktok_room_id
   869-872    _ff_cmd
 20808-20831  _ffprobe_masse
 14632-14648  _fifo_schreiber_wecken
 14420-14425  _find_chromium
  3863-3865   _find_external_recorder
  2614-2616   _find_stream_urls
 13388-13413  _fire_webhooks
  8531-8541   _fork_safe
   977-990    _freeai_chat_sync_metered
  7690-7695   _fundclip_in_den_chat
  7670-7687   _fundclip_knopf
  7660-7667   _fundclip_senden
 19025-19032  _gesprochen_notieren
  4130-4139   _get_ai_session
  8359-8399   _get_live_info
  3311-3318   _get_resolve_semaphore
  9137-9572   _handle_single_tracking
 27219-27221  _hb
 27224-27241  _hb_while
 22095-22106  _healthz_fuer_aufrufer
 27265-27293  _heap_zurueckgeben
 11530-11547  _herkunft_guard
 13832-13834  _highlight_cfg
 13837-13866  _highlight_observe
 12911-12921  _htmlov_basis_url
 14492-14500  _htmlov_bild_schreiben
 14461-14489  _htmlov_dauerbrowser
 14440-14458  _htmlov_screenshot_cmd
 14428-14437  _htmlov_url
 20067-20077  _httpx_proxy
 13421-13433  _in_quiet_hours
 28194-28206  _init_db_oder_abbruch
 29052-29083  _install_fast_eventloop
 13082-13098  _install_faulthandler
 21856-21865  _intel_ensure_schema
 21944-21975  _intel_index_loop
 21877-21894  _intel_index_one
 21910-21941  _intel_index_runde
 21868-21874  _intel_semantic
  5751-5771   _is_authorized
  8898-8919   _is_dead
  2110-2117   _is_process_running
  7146-7153   _is_quiet_hours
  1478-1487   _is_upload_window
  5153-5168   _iso
 11227-11236  _ist_lokal
 11139-11152  _json_error_handler
  6008-6019   _kein_handle_text
  4204-4223   _ki_nach_deckwahl
  4281-4290   _ki_rueckfall_melden
  8773-8780   _kick_cluster_gefunden
  8708-8770   _kick_cluster_weiter
  7195-7237   _kick_follower_count
  7179-7182   _kick_slug
  8678-8705   _kick_ws_pause
 28182-28191  _kickmod_boot
 11596-11613  _koerper_guard
 22816-22827  _kokoro_melden
 22830-22844  _kokoro_sagen
 27530-27533  _lagebild_discord_aufnahme
 27543-27547  _lagebild_kick_chat
 27536-27540  _lagebild_overlay
 27550-27552  _lagebild_spendenziel
 27517-27527  _lagebild_upload
 13450-13452  _latest_popularity
  2044-2053   _laufstand
 27705-27747  _laufstand_loop
 27143-27181  _leistung_erheben
  8246-8273   _link_video_senden
  9124-9135   _live_check_frist_melden
  3045-3058   _live_ohne_stream
 21493-21542  _live_react_loop
 21155-21479  _live_react_worker
  3711-3825   _live_status_aufloesen
 19011-19022  _live_transcript_push
 21481-21491  _live_users
 19588-19658  _living_title_loop
 23618-23690  _local_backup_scan
  5087-5116   _lock_update
 11112-11135  _log_5xx
 27184-27216  _log_schleuse_pruefen
   859-866    _log_sicher
 15469-15481  _looks_like_codec_err
 15464-15466  _looks_like_source_expired
  8617-8626   _loop_erholt
  8583-8614   _loop_fehler
 13101-13110  _loop_heartbeat
 26921-26954  _loop_lag_monitor
 26968-26988  _loop_stockung_melden
 26991-27001  _loop_takt_starten
 13113-13186  _loop_watchdog_thread
 18888-18905  _loyalty_add
 18879-18885  _loyalty_get
 18908-18916  _loyalty_top
  5452-5471   _manual_status
  8921-8922   _mark_dead
 12431-12447  _marketing_loop
 25259-25277  _maybe_handle_command
 27849-27873  _maybe_hype_clip
 24032-24060  _meme_klassifizieren
 20714-20716  _meme_reel_an
 20719-20792  _meme_zusammenschnitt
  4625-4630   _migrate_columns
 25547-25558  _mod_is_exempt
 25561-25566  _mod_warn_first
 25569-25572  _mod_warn_text
 13607-13626  _modlog
 13590-13604  _modlog_schreiben
  1128-1130   _multistream_targets
  3496-3532   _nachschlag_ytdlp
  8544-8545   _nc_create_subprocess_exec
  8548-8549   _nc_create_subprocess_shell
 12545-12562  _news_loop
 13649-13651  _normalize_ingest
  2832-2849   _note_check_duration
 10060-10063  _notify_topic_name
  4226-4231   _nur_free
  4234-4238   _nur_free_sync
  4241-4278   _nur_lokal_sync
  3036-3042   _offline_ergebnis
  3535-3558   _ohne_url_melden
 19047-19055  _oracle_memories
 19342-19376  _oracle_memorize
 19058-19071  _oracle_persona
 19040-19044  _oracle_recent_text
 14055-14056  _ov_atomic_write
 14046-14048  _ov_bar
 17869-17881  _ov_clip_text
 14051-14052  _ov_oneline
 14145-14206  _overlay_kanalweit
 22970-23028  _overlay_push
 14374-14417  _overlay_render_size
 14209-14236  _overlay_sendebild_schreiben
 13718-13722  _overlay_session_reset
 22937-22939  _overlay_src_ok
 14065-14077  _overlay_takt
 17951-17961  _own_invites
 19864-19879  _parakeet_melden
 14369-14371  _parse_size
 15441-15450  _pause_avatar_feeder
  7883-7916   _pause_resume_cmd
 14997-15001  _pause_ruht
  2349-2393   _persist_refreshed_cookies
  2252-2284   _pick_checked_pull_proxy
 11293-11308  _pin_auth_value
 11400-11401  _pin_clear_fail
 11364-11367  _pin_global_gesperrt
 11314-11325  _pin_hmac_schluessel
 11370-11377  _pin_locked
 11380-11397  _pin_note_fail
 11328-11352  _pin_ok
 22718-22743  _piper_pick_model
 22847-22915  _piper_say
 13350-13385  _post_json_threaded
 14336-14354  _probe_video_size
  2138-2155   _proc_is_recorder
 12180-12208  _proxy_pool_refresh_loop
  2218-2249   _proxy_report_recording
  9711-9795   _pruef_runde
  9670-9708   _pruefstand_melden
 27050-27061  _pruefung_verworfen
 13067-13069  _prune_stall_dumps
  2415-2421   _pull_proxy_still
 19737-19763  _push_notify
 11616-11618  _pwa_dir
 12029-12046  _quick_validate_proxy
 13416-13418  _quiet_hours_config
 11559-11592  _rate_guard
  3061-3089   _raumsperre_fragen
 18849-18855  _react_warn
  8446-8485   _reap_proc
 11246-11262  _rebinding_melden
 10404-10471  _rec_auto_abschalten
 10351-10401  _rec_frueh_getrennt
 10216-10296  _rec_kategorie_melden
 10299-10348  _rec_totstreak_fortschreiben
  2872-2894   _record_check_outcome
   854-856    _redact_stream_urls
 12107-12177  _refresh_proxy_pool
  2649-2740   _resolve_via_html
  3092-3288   _resolve_via_webcast_api_v2
  3356-3444   _resolve_via_ytdlp
 24815-24908  _resolve_youtube_ingest
  2625-2646   _resolver_stumm
 13701-13712  _restream_active_sources
 15004-15160  _restream_avatar_feeder_start
 15163-15173  _restream_avatar_feeder_stop
 20909-21047  _restream_chat_guardian
 13869-13954  _restream_chat_push
 14031-14041  _restream_chat_push_async
 14651-14668  _restream_chatbild_start
 28077-28132  _restream_durchreicher
 15423-15438  _restream_fueller_cmd
 14503-14629  _restream_html_overlay_start
 14671-14691  _restream_html_overlay_stop
 21794-21807  _restream_liste_abgleichen
 13660-13683  _restream_overlay_files
 21545-21577  _restream_platform_state
 21753-21788  _restream_resume_after_restart
 13985-14002  _restream_soll_schreiben
 14005-14028  _restream_status_schreiben
 15299-15373  _restream_tts_enqueue_wav
 14282-14330  _restream_tts_feeder
 14279-14280  _restream_tts_fifo_path
 15250-15281  _restream_tts_start
 15283-15297  _restream_tts_stop
 21583-21750  _restream_verify_loop
 23583-23595  _retention_loop
 23577-23580  _retention_scan
  2993-2995   _room_is_abo
  6559-6714   _run_ai_call
 13209-13222  _run_async_from_flask
 29041-29049  _run_selfcheck_and_exit
 23598-23609  _s3_client
  8953-9000   _safe_send
  9024-9083   _safe_send_eins
  5415-5431   _sample_net_throughput
 29021-29038  _sc_bericht
 28962-29018  _sc_dienste
 28869-28959  _sc_ki_und_stimme
 28820-28866  _sc_umgebung
  2938-2968   _schedule_next_check
 23533-23574  _scheduler_loop
  4633-4635   _schema_pk
 13225-13230  _scraper_session
 25575-25614  _screen_full
 12607-12644  _sec_headers
  2609-2611   _select_stream_from_data_section
 28730-28817  _selfcheck
 10072-10106  _send_live_notice
  1501-1505   _should_defer_upload
 24125-24163  _shrink_for_discord
 11621-11654  _sicheres_ziel
 23413-23451  _sicherheits_erinnerung_loop
 27770-27787  _sign_health_check
 27790-27809  _sign_health_loop
  5171-5201   _sitzung_bestimmen
 22075-22088  _sparen_lage
  8561-8572   _spawn
 29474-29504  _spawn_from_flask
 27064-27070  _speicher_maps
 27073-27088  _speicher_pflegen
 20079-20377  _start_chat_listener
 27033-27047  _start_gesperrt
 13189-13206  _start_loop_watchdog
 12493-12542  _stats_loop
 12472-12475  _stats_output_path
 12478-12490  _stats_write
 22803-22813  _stimme_laenge
 22755-22769  _stimme_saubern
 22776-22800  _stimme_schon_gesagt
  9651-9667   _storage_cleanup_loop
 27829-27836  _story_for
  3887-3893   _stream_url_expiry
  3895-3900   _stream_url_ttl
 17914-17921  _streamer_persona_get
 23715-23875  _system_backup
 23884-23914  _system_backup_loop
 13027-13045  _task_auf_bot_schleife
 26573-26589  _telegram_befehlsmenue
  8629-8675   _telegram_polling_fehler
 26605-26640  _telegram_starten
  1559-1586   _telegram_ziele
 11981-12020  _test_proxy
 12403-12419  _testpush_resolve_live
 20803-20805  _text_schreiben
  9010-9021   _tg_abgelehnt_melden
  8213-8221   _tg_botname
  9003-9007   _tg_html_modus
  8171-8210   _tg_ki_dialog
 10124-10134  _tg_migriert_laden
 10120-10121  _tg_migriert_pfad
  8924-8945   _tg_sprache_setzen
  9934-9944   _tg_topics_load_into_mem
  9931-9932   _tg_topics_path
  9946-9953   _tg_topics_save
 19533-19561  _titel_setzen
 19564-19585  _titel_verteilen
 11265-11275  _token_ok
 10031-10047  _topic_anlegen
  9956-9963   _topic_forget
 13436-13447  _tracking_max_duration
  4901-4915   _tracking_remove_cleanup
  4932-4944   _tracking_resume_cleanup
  1946-1969   _try_attach_file_handler
 22745-22753  _tts_cleanup
 27489-27509  _tunnel_lage
 27650-27702  _tunnel_wacht_loop
 22246-22297  _twitch_channel_status
 25617-25778  _twitch_chat_loop
 24569-24582  _twitch_clip_versuchen
 25428-25534  _twitch_eventsub_loop
  1690-1710   _upload_queue_abarbeiten
  1537-1557   _upload_queue_add
  1655-1663   _upload_queue_count
  1713-1757   _upload_queue_eintrag
  1507-1511   _upload_queue_load
  1760-1793   _upload_queue_nachher
  1497-1499   _upload_queue_path
  1640-1644   _upload_queue_remove
  1531-1535   _upload_queue_save
  1514-1529   _upload_queue_schreibbar
  1647-1653   _upload_queue_update
 10522-10546  _upload_rest_sichern
  1665-1687   _upload_window_loop
  8419-8426   _uptime_s
 13637-13646  _url_host
  3561-3659   _url_nachschlag
   937-941    _usage_record_claude
 27942-27964  _v37_pause_source
 27906-27916  _v37_restream_restart
 27919-27939  _v37_unpause_source
  8847-8891   _verbindung_verloren
  7277-7321   _viewer_sample_loop
  5204-5218   _volltext_ablegen
 11404-11407  _wants_html
  8429-8443   _warn_empty_env
 27296-27421  _watchdog_loop
 25055-25063  _wchat_thank_ok
 27617-27647  _werkzeug_wacht_loop
 19805-19843  _whisper_get_model
  8520-8528   _whisper_native_section
 18836-18842  _whisper_pool
 19969-20003  _whisper_segments
 19845-19861  _whisper_stumm
 19882-19966  _whisper_transcribe
 14118-14142  _write_restream_overlay
 14080-14115  _write_restream_overlay_async
 25954-25999  _youtube_api_chat_loop
 22300-22394  _youtube_api_status
 22397-22469  _youtube_channel_status
 26002-26175  _youtube_chat_loop
 24585-24610  _youtube_clip_versuchen
 24914-24927  _youtube_restream_autoconfig
 24930-24954  _youtube_restream_autoconfig_inner
 25024-25052  _youtube_send
 22537-22578  _youtube_set_channel
 24957-24991  _yt_access_token
 24783-24812  _yt_api_get
 25825-25884  _yt_api_nachricht
 25804-25822  _yt_bezahlt
 25890-25951  _yt_chat_lesen
 24994-25012  _yt_live_chat_id
 25020-25021  _yt_sendrate_cfg
 25781-25801  _yt_timeout
  3335-3336   _ytdlp_detect_available
  3351-3353   _ytdlp_einzeln
  3338-3349   _ytdlp_note_result
 13072-13074  _zombie_child_count
  7240-7274   _zuschauer_holen
 27123-27140  _zustand_kennzahlen
  8293-8317   about
  4814-4818   add_ai_log_entry
  5226-5323   add_recording
  4870-4893   add_tracking
  6717-6750   ai
  4381-4480   ai_chat
  4580-4590   ai_history_append
  4592-4597   ai_history_clear
  4569-4578   ai_history_load
  4554-4567   ai_rate_limit_check
  6779-6787   aireset
 19209-19228  azrael_chat
 26180-26283  brain_cmd
  3903-3908   build_recording_cmd
  4896-4899   bulk_add_trackings
  7560-7624   bulkadd
  9798-9914   check_all_trackings
  4947-4959   claim_live_transition
 18007-18768  class KickModerator
 15484-17757  class RestreamManager
  5119-5120   class _AufnahmeLockVerloren
  8783-8844   class _KickClusterSuche
 12291-12333  classify_proxy_anonymity
  6825-7022   cleanup
  5692-5698   cleanup_old_recordings
  5144-5151   clear_recording
 24613-24634  clip_moment
  7758-7834   cookies_cmd
  7837-7880   cookies_datei_cmd
  4861-4867   count_trackings_for_chat
  4801-4812   decide_preferred_recorder
  6217-6364   diag
 26454-26516  einnahmen_cmd
  4762-4778   finish_recording_attempt
  4920-4922   get_all_active_trackings
  5325-5328   get_all_recordings
  4740-4743   get_archive_entry
  2455-2460   get_cookie_health
  5395-5401   get_event_log
  4785-4799   get_last_recording_attempt
  3662-3704   get_live_status
  5406-5409   get_priority_poll_interval
  4780-4783   get_recent_recording_attempts
  5330-5333   get_recording_by_id
  4070-4099   get_redis
  5686-5690   get_storage_stats
  5445-5447   get_tiktok_status_distribution
  4961-4970   get_tracking_state
  4917-4918   get_trackings_for_group
 10610-11078  handle_recording_finished
 26565-26570  hilfe_cmd
  4648-4713   init_db
  5968-6006   live
  9086-9116   live_check_worker
  4154-4201   llm_chat
  4311-4352   llm_chat_sync
  4296-4308   llm_list_models
  5354-5387   log_event
  2072-2105   log_recording_failure
  8030-8087   logs_cmd
 28441-28720  main
  6753-6776   on_ai_media
  8164-8168   on_ai_reply
  8276-8290   on_azrael_mention
  8322-8354   on_callback
 10179-10197  on_chat_migration
  8230-8243   on_link_video
 19234-19339  oracle_handle
  7919-7922   pause_tracking
  5741-5746   profile_keyboard
  5921-5965   quelle
  7981-8027   quota
  9574-9648   reaper_loop
  5441-5443   record_tiktok_status
  6792-6822   recstatus
  4101-4109   redis_get_json
  4112-4118   redis_set_json
 26592-26602  report_cmd
 12336-12338  report_proxy_result
  2743-2785   resolve_tiktok_live_stream
  7925-7928   resume_tracking
 26643-26901  run_bot
 12924-13018  run_flask
  4821-4827   save_tiktok_check
  5123-5142   set_recording_file
  4925-4929   set_tracking_paused
 26550-26562  spenden_cmd
 10203-10214  split_and_send_video
  5831-5873   start
  4746-4760   start_recording_attempt
  7025-7063   stats
  5610-5663   stop_manual_recording
  7931-7978   stoprec
  7627-7657   suche_cmd
  7164-7172   summary_cmd
  8090-8161   sysres
  6366-6510   teststream
  5875-5916   tiktok
  7698-7755   topusers
  6054-6116   track
  6022-6051   track_exact
  6148-6215   tracklist
  5474-5608   trigger_manual_recording
  5049-5084   try_acquire_recording_lock
 26519-26547  unpause_cmd
  6118-6146   untrack
 26338-26451  update_cmd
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
ausschnitt.py          aufraeumen, beginn, class GehtNicht, cmd, ordner, quelle_von, schneiden, vergessen, ziel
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
fundclip.py            anmelden, aus_knopf, ausfuehren, configure, gruppen, knoepfe, lage, meldung, starten, unterschrift, verwerfen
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
