# NIGHTCRAWLER — Navigationskarte

Erzeugt von `python tools/ncpatch.py map`. Nach jeder Änderung an
Routen, Slash-Commands oder Top-Level-Funktionen neu erzeugen.
Zahlen sind Zeilennummern für `ncpatch show` / `ncpatch sym`.

## Flask-Routen in bot.py (34)

```
 12116  GET              /                                                dashboard
 13647  GET              /api/abo/status                                  api_abo_status
 13628  DELETE           /api/annotations/<int:aid>                       api_annotation_delete
 12733  GET              /api/automation/status                           api_automation_status
 12755  POST             /api/automation/toggle                           api_automation_toggle
 23084  GET              /api/channel/categories                          api_channel_categories
 23090  POST             /api/channel/set                                 api_channel_set
 22933  GET              /api/channels/status                             api_channels_status
 22641  GET/DELETE       /api/clip/<fn>                                   api_clip_file
 22624  GET              /api/clips                                       api_clips
 22670  POST/DELETE      /api/clips/clear                                 api_clips_clear
 22570  GET              /api/debug/threads                               api_debug_threads
 13633  GET              /api/events                                      api_events
 13124  GET              /api/events/stream                               api_events_stream
 12970  GET              /api/health                                      api_health
 22601  POST             /api/highlights/config                           api_highlights_config
 12046  POST             /api/login                                       dashboard_login_submit
 13865  GET/POST         /api/notifications/quiet-hours                   api_quiet_hours
 13053  GET              /api/notify/status                               api_notify_status
 13064  POST             /api/notify/test                                 api_notify_test
 13701  GET              /api/proxy/heatmap                               api_proxy_heatmap
 13678  GET              /api/proxy/trend                                 api_proxy_trend
 22688  GET              /api/tts/<fn>                                    api_tts_file
 23518  GET              /api/upload_window                               api_upload_window
 13226  GET              /archive/<int:eid>/download                      archive_download
 13252  GET              /download/<int:recording_id>                     download
 13185  GET              /health                                          health
 22438  GET              /healthz                                         healthz
 12037  GET              /login                                           dashboard_login_page
 12071  GET              /logout                                          dashboard_logout
 12078  GET              /manifest.webmanifest                            pwa_manifest
 23499  GET              /overlay                                         overlay_page
 12102  GET              /pwa-icon-<variant>.png                          pwa_icon
 12088  GET              /sw.js                                           pwa_service_worker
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

## Top-Level-Symbole in bot.py (685 Funktionen, 4 Klassen)

```
 28563-28585  _abbruch_datenbank_unlesbar
 11005-11008  _ablauf_aus_cmd
  3077-3078   _abo_key
  3098-3116   _abo_probe_dump
 28825-28841  _abschied_wachen
 28844-28862  _abschluss
 28706-28743  _absturz_reste_sichern
 18524-18533  _ad_allowlist
 19554-19560  _agent_for
 19563-19579  _ai_telemetry
 20209-20227  _alert
 23944-23987  _alert_monitor_loop
 20955-21012  _alte_beilagen_einsammeln
 24395-24457  _announce_loop
  4029-4039   _anthropic_key
  4042-4044   _anthropic_model
 11544-11547  _arg_int
  3069-3074   _as_dict
 28228-28237  _async_exc_handler
 20432-20454  _audio_tap_cmd
 21524-21583  _audio_tap_melden
 20468-20492  _audio_tap_sammler
 24730-24779  _aufnahme_an_server
 10838-10880  _aufnahme_beim_stopp_sichern
 20897-20918  _aufnahme_chat_ausklang
 20878-20894  _aufnahme_chat_beginnen
 21040-21061  _aufnahme_chat_dienst
 21265-21337  _aufnahme_chat_einarbeiten
 20873-20875  _aufnahme_chat_modus
 21064-21113  _aufnahme_chat_nachtrag
 20921-20952  _aufnahme_chat_vormerken
 21031-21037  _aufnahme_chat_wecken
 10999-11002  _aufnahme_datei
 27340-27342  _aufnahme_deckel
 21116-21142  _aufnahme_fertigmachen
 24644-24713  _aufnahme_nach_discord
  1776-1797   _aufnahme_nachbereiten
 10883-10901  _aufnahme_platz_frei
 10913-10996  _aufnahme_stall_waechter
 11011-11055  _aufnahme_uebergeben
 10743-10797  _aufnahme_verteilen
 24367-24392  _aufnahmefenster_loop
 28672-28703  _aufnahmen_abschliessen
 28588-28651  _aufraeumen
 18509-18521  _aussprechen
 11836-11905  _auth_cookie
 11790-11832  _auth_guard
  2297-2302   _auto_on
 22269-22295  _auto_restream_loop
 15615-15648  _avatar_figur_anwenden
 15214-15227  _avatar_figur_melden
 15577-15612  _avatar_figur_tauschen
 15169-15211  _avatar_frames_laden
 15230-15268  _avatar_mund_laden
 15271-15287  _avatar_mundlage
  1345-1362   _avatar_pfade
 15290-15304  _avatar_satz_fehlt
 15382-15395  _avatar_satz_holen
 15372-15379  _avatar_satz_kennung
 15307-15369  _avatar_satz_laden
 25658-25661  _azrael_angesprochen
 18559-18572  _azrael_brain_kontext
 25826-25846  _azrael_broadcast_reply
 25609-25640  _azrael_chat_reply
 25581-25606  _azrael_chat_should_reply
 25739-25741  _azrael_gate_cfg
  4585-4601   _azrael_ki
 19582-19596  _azrael_live_state
  4604-4627   _azrael_lokal
 23382-23396  _azrael_overlay_state
 19638-19646  _azrael_persona_kern
 20115-20172  _azrael_proactive_loop
 25643-25655  _azrael_quote
 19409-19448  _azrael_reaction_to_chats
 25744-25751  _azrael_reply_all_chats
  4630-4645   _azrael_schweigt_melden
 25568-25578  _azrael_self_names
 25822-25823  _azrael_send_to
 15130-15166  _azrael_spricht
 15777-15790  _azrael_stimme_stumm
 19602-19635  _azrael_system
 24069-24072  _backup_active
 24150-24163  _backup_loop
  6001-6024   _betreiber_pruefen
 27433-27437  _betrieb
 28301-28310  _brain_crowdsec_snap
 28469-28472  _brain_db_health
 26631-26671  _brain_fragen
 23865-23874  _brain_growth_loop
 12245-12272  _brain_growth_snapshot
  2988-3022   _brain_hint_delay
 28373-28408  _brain_moderation_snap
  7243-7271   _brain_notify
 28475-28497  _brain_recording_snap
 28313-28370  _brain_restream_health
 28500-28513  _brain_tiktok_status_snap
 13099-13120  _browser_push
 14758-14767  _bruecke_leinwand
 15858-15862  _build_restream_cmd
  6027-6054   _can_stop_tracking
  2408-2430   _capture_set_cookies
 13731-13734  _cfg_get
 13737-13739  _cfg_set
 23041-23080  _channel_set_all
 25681-25684  _chat_antworten
 25664-25678  _chat_azrael
 14174-14177  _chat_connected
 14180-14196  _chat_disconnected
 21025-21028  _chat_einarbeiten_async
 19844-19864  _chat_hype
 10193-10223  _chat_is_forum
 25703-25733  _chat_ki_einstufen
 20839-20867  _chat_listener_abbauen
 19867-19879  _chat_meme_pruefen
 10406-10441  _chat_migriert
 10444-10445  _chat_migriert_async
 14210-14212  _chat_sanitize
 25781-25813  _chat_senden
 25816-25819  _chat_senden_ok
 14159-14171  _chat_stat
  4457-4469   _check_ai_models_sync
 12440-12483  _classify_pool_anonymity
   963-985    _claude_chat_sync_metered
 11589-11595  _client_ip
 25207-25221  _clip_chat_ass
 24541-24587  _clip_prune
 24590-24600  _clip_recfile_for
 25118-25195  _clip_schneiden
 25224-25230  _clip_should_velocity
 24782-24868  _clip_to_discord
 21226-21231  _clips_abwarten
  4239-4248   _close_ai_session
 25877-25886  _cohost_broadcast
 25862-25863  _cohost_cfg
 25914-25926  _cohost_fire_highlight
 25866-25874  _cohost_gate
 25889-25911  _cohost_highlight
  7658-7719   _cookie_alarm_loop
  2498-2499   _cookie_autofetch_info
  2482-2486   _cookie_autorefresh_info
 27898-27920  _cookie_bezug_loop
 27923-27948  _cookie_bezug_runde
  2385-2389   _cookie_header
 11598-11603  _cookie_sicher
  2511-2525   _cookies_selbst_holen
  4735-4737   _create_index_safe
  7561-7571   _daily_summary_loop
  3555-3580   _darf_ytdlp_nachschlagen
 13267-13288  _dashboard_adresse
 11618-11622  _dashboard_hostnamen
  1668-1698   _dashboard_trackings_umziehen
 25198-25204  _datei_weg
 23918-23941  _db_maintenance_loop
  7459-7506   _db_vacuum_loop
 13291-13300  _deck_intern_url
  1975-1986   _diag_path_owner
 19934-19979  _director_finalize
 21514-21521  _director_for
 19883-19931  _director_mark
 25020-25023  _disc_state_get
 25026-25041  _disc_state_set
 24716-24727  _discord_aufnahme_gilden
 23846-23855  _discord_bot_starten
 23809-23820  _discord_einladung_merken
 23858-23862  _discord_invite
 23823-23843  _discord_kontext
 24981-25017  _discord_live_thread
 20175-20181  _discord_notify
 23781-23806  _discord_ops_alert
 24879-24977  _discord_post_user
 24460-24466  _discord_stop
  7574-7655   _disk_alarm_loop
 27769-27820  _disk_autoclean
 28084-28097  _disk_guard_loop
 15109-15116  _drossel_hoeher
 15105-15106  _drossel_stufe
 15119-15127  _drossel_zuruecksetzen
 13469-13471  _dump_all_threads
 27440-27454  _einstellungen_startzeile
  2557-2638   _ensure_cookie_file_netscape
 10294-10297  _ensure_notify_topic
 12590-12627  _ensure_proxy_ready
 10233-10256  _ensure_topic
   800-802    _env_int
   805-807    _env_int_range
 20200-20206  _event_webhook
 13957-13970  _evolution_loop
  6750-6784   _extract_file_payload
  1650-1665   _fanout_ziele
 28865-28930  _fatal_vom_botteil
 27345-27360  _fd_grenze_anheben
  5460-5470   _fehler_text
 11535-11541  _feld_falsch_handler
 12339-12357  _fetch_proxy_list
 20808-20836  _fetch_tiktok_room_id
   887-890    _ff_cmd
 21239-21262  _ffprobe_masse
 15033-15049  _fifo_schreiber_wecken
 14821-14826  _find_chromium
  3950-3952   _find_external_recorder
  2701-2703   _find_stream_urls
 13780-13805  _fire_webhooks
  8729-8739   _fork_safe
   996-1009   _freeai_chat_sync_metered
  7888-7893   _fundclip_in_den_chat
  7868-7885   _fundclip_knopf
  7858-7865   _fundclip_senden
 19465-19472  _gesprochen_notieren
  4227-4236   _get_ai_session
  8557-8597   _get_live_info
  3398-3405   _get_resolve_semaphore
  9394-9798   _handle_single_tracking
 27553-27555  _hb
 27558-27575  _hb_while
 22555-22566  _healthz_fuer_aufrufer
 27599-27627  _heap_zurueckgeben
 11909-11926  _herkunft_guard
 14224-14226  _highlight_cfg
 14229-14258  _highlight_observe
 13303-13313  _htmlov_basis_url
 14893-14901  _htmlov_bild_schreiben
 14862-14890  _htmlov_dauerbrowser
 14841-14859  _htmlov_screenshot_cmd
 14829-14838  _htmlov_url
 20494-20504  _httpx_proxy
 13813-13825  _in_quiet_hours
 28528-28541  _init_db_oder_abbruch
 29538-29569  _install_fast_eventloop
 13474-13490  _install_faulthandler
 22315-22324  _intel_ensure_schema
 22403-22434  _intel_index_loop
 22336-22353  _intel_index_one
 22369-22400  _intel_index_runde
 22327-22333  _intel_semantic
  5979-5999   _is_authorized
  9096-9117   _is_dead
  2197-2204   _is_process_running
  7273-7280   _is_quiet_hours
  1498-1507   _is_upload_window
  5272-5287   _iso
 11606-11615  _ist_lokal
 25758-25759  _ist_orakel_befehl
 11518-11531  _json_error_handler
  6236-6247   _kein_handle_text
  4301-4320   _ki_nach_deckwahl
  4378-4387   _ki_rueckfall_melden
  8971-8978   _kick_cluster_gefunden
  8906-8968   _kick_cluster_weiter
  7322-7364   _kick_follower_count
  7306-7309   _kick_slug
  8876-8903   _kick_ws_pause
 28516-28525  _kickmod_boot
 11975-11992  _koerper_guard
 23276-23287  _kokoro_melden
 23290-23304  _kokoro_sagen
 27864-27867  _lagebild_discord_aufnahme
 27877-27881  _lagebild_kick_chat
 27870-27874  _lagebild_overlay
 27884-27886  _lagebild_spendenziel
 27851-27861  _lagebild_upload
 13842-13844  _latest_popularity
  2131-2140   _laufstand
 28039-28081  _laufstand_loop
 27477-27515  _leistung_erheben
 22017-22031  _leitungswacht_loop
  8444-8471   _link_video_senden
  9332-9343   _live_check_frist_melden
  9345-9372   _live_ende_global
 10346-10349  _live_melden
 10352-10375  _live_meldung_zustellen
  3132-3145   _live_ohne_stream
 21924-21973  _live_react_loop
 21586-21910  _live_react_worker
  9375-9391   _live_sitzung_fortsetzen
  3798-3912   _live_status_aufloesen
 19451-19462  _live_transcript_push
 21912-21922  _live_users
 20040-20112  _living_title_loop
 24075-24147  _local_backup_scan
  5186-5215   _lock_update
 11491-11514  _log_5xx
 27518-27550  _log_schleuse_pruefen
   877-884    _log_sicher
 15870-15882  _looks_like_codec_err
 15865-15867  _looks_like_source_expired
  8815-8824   _loop_erholt
  8781-8812   _loop_fehler
 13493-13502  _loop_heartbeat
 27251-27284  _loop_lag_monitor
 27298-27318  _loop_stockung_melden
 27321-27331  _loop_takt_starten
 13505-13578  _loop_watchdog_thread
 19345-19362  _loyalty_add
 19336-19342  _loyalty_get
 19365-19373  _loyalty_top
  5571-5590   _manual_status
  5654-5666   _manuell_fortsetzen
  5600-5603   _manuell_gesperrt
  5606-5651   _manuell_uebergeben
  9119-9120   _mark_dead
 12810-12826  _marketing_loop
 25762-25778  _maybe_handle_command
 28183-28207  _maybe_hype_clip
 24510-24538  _meme_klassifizieren
 21145-21147  _meme_reel_an
 21150-21223  _meme_zusammenschnitt
  4722-4727   _migrate_columns
 25690-25700  _mod_gescheitert
 25991-26002  _mod_is_exempt
 28544-28560  _mod_schalter_laden
 26005-26010  _mod_warn_first
 13999-14018  _modlog
 13982-13996  _modlog_schreiben
  1148-1150   _multistream_targets
 28746-28786  _nachlauf_nachholen
  1604-1605   _nachlauf_pfad
  1608-1617   _nachlauf_vermerk
  3583-3619   _nachschlag_ytdlp
  8742-8743   _nc_create_subprocess_exec
  8746-8747   _nc_create_subprocess_shell
 26725-26734  _neustart_hinweis
 12924-12941  _news_loop
 14041-14043  _normalize_ingest
  2919-2936   _note_check_duration
 10288-10291  _notify_topic_name
  4323-4328   _nur_free
  4331-4335   _nur_free_sync
  4338-4375   _nur_lokal_sync
  3123-3129   _offline_ergebnis
 11112-11134  _offline_melden
  3622-3645   _ohne_url_melden
 19487-19495  _oracle_memories
 19794-19828  _oracle_memorize
 19498-19511  _oracle_persona
 19480-19484  _oracle_recent_text
 14456-14457  _ov_atomic_write
 14447-14449  _ov_bar
 18446-18458  _ov_clip_text
 14452-14453  _ov_oneline
 14546-14607  _overlay_kanalweit
 23431-23492  _overlay_push
 14775-14818  _overlay_render_size
 14610-14637  _overlay_sendebild_schreiben
 14110-14114  _overlay_session_reset
 23398-23400  _overlay_src_ok
 14466-14478  _overlay_takt
 18539-18556  _own_invites
 20291-20306  _parakeet_melden
 14770-14772  _parse_size
 15842-15851  _pause_avatar_feeder
  8081-8114   _pause_resume_cmd
 15398-15402  _pause_ruht
  2436-2480   _persist_refreshed_cookies
  2339-2371   _pick_checked_pull_proxy
 11672-11687  _pin_auth_value
 11779-11780  _pin_clear_fail
 11743-11746  _pin_global_gesperrt
 11693-11704  _pin_hmac_schluessel
 11749-11756  _pin_locked
 11759-11776  _pin_note_fail
 11707-11731  _pin_ok
 23178-23203  _piper_pick_model
 23307-23376  _piper_say
 13742-13777  _post_json_threaded
 14737-14755  _probe_video_size
  2225-2242   _proc_is_recorder
  7524-7535   _protokoll_loop
  7509-7521   _protokolle_kuerzen
 12559-12587  _proxy_pool_refresh_loop
  2305-2336   _proxy_report_recording
  9937-10021  _pruef_runde
  9896-9934   _pruefstand_melden
 27384-27395  _pruefung_verworfen
 13459-13461  _prune_stall_dumps
  2502-2508   _pull_proxy_still
 20185-20197  _push_notify
 11995-11997  _pwa_dir
 12408-12425  _quick_validate_proxy
 13808-13810  _quiet_hours_config
 11938-11971  _rate_guard
  3148-3176   _raumsperre_fragen
 19306-19312  _react_warn
  8644-8683   _reap_proc
 11625-11641  _rebinding_melden
 10673-10740  _rec_auto_abschalten
 10620-10670  _rec_frueh_getrennt
 10485-10565  _rec_kategorie_melden
 10568-10617  _rec_totstreak_fortschreiben
  2959-2981   _record_check_outcome
   872-874    _redact_stream_urls
 12486-12556  _refresh_proxy_pool
  2736-2827   _resolve_via_html
  3179-3375   _resolve_via_webcast_api_v2
  3443-3531   _resolve_via_ytdlp
 25296-25389  _resolve_youtube_ingest
  2712-2733   _resolver_stumm
  7057-7086   _reste_entfernen
 14093-14104  _restream_active_sources
 15405-15561  _restream_avatar_feeder_start
 15564-15574  _restream_avatar_feeder_stop
 21340-21478  _restream_chat_guardian
 14261-14355  _restream_chat_push
 14432-14442  _restream_chat_push_async
 15052-15069  _restream_chatbild_start
 28411-28466  _restream_durchreicher
 15824-15839  _restream_fueller_cmd
 14904-15030  _restream_html_overlay_start
 15072-15092  _restream_html_overlay_stop
 22253-22266  _restream_liste_abgleichen
 14052-14075  _restream_overlay_files
 21976-22011  _restream_platform_state
 22204-22247  _restream_resume_after_restart
 14386-14403  _restream_soll_schreiben
 14406-14429  _restream_status_schreiben
 15700-15774  _restream_tts_enqueue_wav
 14683-14731  _restream_tts_feeder
 14680-14681  _restream_tts_fifo_path
 15651-15682  _restream_tts_start
 15684-15698  _restream_tts_stop
 22034-22201  _restream_verify_loop
 24040-24052  _retention_loop
 24034-24037  _retention_scan
  3080-3082   _room_is_abo
  6787-6946   _run_ai_call
 13601-13614  _run_async_from_flask
 29527-29535  _run_selfcheck_and_exit
 24055-24066  _s3_client
  9152-9205   _safe_send
  9229-9291   _safe_send_eins
  5534-5550   _sample_net_throughput
 29507-29524  _sc_bericht
 29448-29504  _sc_dienste
 29355-29445  _sc_ki_und_stimme
 29306-29352  _sc_umgebung
  3025-3055   _schedule_next_check
 23990-24031  _scheduler_loop
  4730-4732   _schema_pk
 13617-13622  _scraper_session
 12996-13036  _sec_headers
  2696-2698   _select_stream_from_data_section
 29210-29303  _selfcheck
 10300-10334  _send_live_notice
  1521-1525   _should_defer_upload
 24603-24641  _shrink_for_discord
 12000-12033  _sicheres_ziel
 23877-23915  _sicherheits_erinnerung_loop
 28104-28121  _sign_health_check
 28124-28143  _sign_health_loop
  5290-5320   _sitzung_bestimmen
 22535-22548  _sparen_lage
  8759-8770   _spawn
 29962-29992  _spawn_from_flask
 27398-27404  _speicher_maps
 27407-27422  _speicher_pflegen
  5260-5269   _staffel_eintragen
 11058-11089  _staffel_waechter
 28789-28809  _start_aufraeumen
 20506-20805  _start_chat_listener
 27363-27381  _start_gesperrt
 13581-13598  _start_loop_watchdog
 12872-12921  _stats_loop
 12851-12854  _stats_output_path
 12857-12869  _stats_write
 23263-23273  _stimme_laenge
 23215-23229  _stimme_saubern
 23236-23260  _stimme_schon_gesagt
 28654-28669  _stopp_einleiten
  9877-9893   _storage_cleanup_loop
 28163-28170  _story_for
  3974-3980   _stream_url_expiry
  3982-3987   _stream_url_ttl
 11092-11109  _stream_vorbei
 18491-18498  _streamer_persona_get
 24172-24332  _system_backup
 24341-24364  _system_backup_loop
  7538-7558   _taeglich
 13419-13437  _task_auf_bot_schleife
 26899-26915  _telegram_befehlsmenue
  8827-8873   _telegram_polling_fehler
 26931-26966  _telegram_starten
  1620-1647   _telegram_ziele
 12360-12399  _test_proxy
 12782-12798  _testpush_resolve_live
 21234-21236  _text_schreiben
  9215-9226   _tg_abgelehnt_melden
  8411-8419   _tg_botname
  9208-9212   _tg_html_modus
  8369-8408   _tg_ki_dialog
 10393-10403  _tg_migriert_laden
 10389-10390  _tg_migriert_pfad
  9122-9144   _tg_sprache_setzen
 10162-10172  _tg_topics_load_into_mem
 10159-10160  _tg_topics_path
 10174-10181  _tg_topics_save
 19985-20013  _titel_setzen
 20016-20037  _titel_verteilen
 11644-11654  _token_ok
 10259-10275  _topic_anlegen
 10184-10191  _topic_forget
 13828-13839  _tracking_max_duration
  5000-5014   _tracking_remove_cleanup
  5031-5043   _tracking_resume_cleanup
  2033-2056   _try_attach_file_handler
 23205-23213  _tts_cleanup
 27823-27843  _tunnel_lage
 27984-28036  _tunnel_wacht_loop
 22706-22757  _twitch_channel_status
 26096-26150  _twitch_chat_loop
 25047-25060  _twitch_clip_versuchen
 26061-26077  _twitch_ereignis
 25937-25983  _twitch_eventsub_loop
 26044-26058  _twitch_kanal
 26080-26093  _twitch_lesen
 26032-26041  _twitch_zugang
 26737-26777  _update_lauf
 26720-26722  _update_neustart
  1583-1601   _upload_nach_neustart
  1751-1773   _upload_queue_abarbeiten
  1557-1581   _upload_queue_add
  1716-1724   _upload_queue_count
  1800-1844   _upload_queue_eintrag
  1527-1531   _upload_queue_load
  1847-1880   _upload_queue_nachher
  1517-1519   _upload_queue_path
  1701-1705   _upload_queue_remove
  1551-1555   _upload_queue_save
  1534-1549   _upload_queue_schreibbar
  1708-1714   _upload_queue_update
 10800-10835  _upload_rest_sichern
  1726-1748   _upload_window_loop
  8617-8624   _uptime_s
 14029-14038  _url_host
  3648-3746   _url_nachschlag
   956-960    _usage_record_claude
  7851-7855   _userinfo_antwort
 28276-28298  _v37_pause_source
 28240-28250  _v37_restream_restart
 28253-28273  _v37_unpause_source
  9045-9089   _verbindung_verloren
  7404-7448   _viewer_sample_loop
  5323-5337   _volltext_ablegen
 11783-11786  _wants_html
  8627-8641   _warn_empty_env
 27630-27755  _watchdog_loop
 25540-25548  _wchat_thank_ok
 27951-27981  _werkzeug_wacht_loop
 20232-20270  _whisper_get_model
  8718-8726   _whisper_native_section
 19293-19299  _whisper_pool
 20396-20430  _whisper_segments
 20272-20288  _whisper_stumm
 20309-20393  _whisper_transcribe
 14519-14543  _write_restream_overlay
 14481-14516  _write_restream_overlay_async
 26309-26354  _youtube_api_chat_loop
 22760-22854  _youtube_api_status
 22857-22929  _youtube_channel_status
 26357-26511  _youtube_chat_loop
 25063-25088  _youtube_clip_versuchen
 25395-25408  _youtube_restream_autoconfig
 25411-25435  _youtube_restream_autoconfig_inner
 25505-25537  _youtube_send
 22997-23038  _youtube_set_channel
 25438-25472  _yt_access_token
 25264-25293  _yt_api_get
 26217-26239  _yt_api_nachricht
 26195-26214  _yt_bezahlt
 26245-26306  _yt_chat_lesen
 25475-25493  _yt_live_chat_id
 26177-26179  _yt_loeschen
 26153-26164  _yt_moderieren
 26185-26192  _yt_seit
 25501-25502  _yt_sendrate_cfg
 26167-26174  _yt_timeout
  3422-3423   _ytdlp_detect_available
  3438-3440   _ytdlp_einzeln
  3425-3436   _ytdlp_note_result
 13464-13466  _zombie_child_count
  7367-7401   _zuschauer_holen
 27457-27474  _zustand_kennzahlen
  8491-8515   about
  4913-4917   add_ai_log_entry
  5345-5442   add_recording
  4969-4992   add_tracking
  6949-6982   ai
  4478-4577   ai_chat
  4677-4687   ai_history_append
  4689-4694   ai_history_clear
  4666-4675   ai_history_load
  4651-4664   ai_rate_limit_check
  7011-7019   aireset
 19649-19679  azrael_chat
 26516-26619  brain_cmd
  3990-3995   build_recording_cmd
  4995-4998   bulk_add_trackings
  7722-7786   bulkadd
 10024-10142  check_all_trackings
  5046-5058   claim_live_transition
 18575-19225  class KickModerator
 15885-18326  class RestreamManager
  5218-5219   class _AufnahmeLockVerloren
  8981-9042   class _KickClusterSuche
 12670-12712  classify_proxy_anonymity
  7089-7149   cleanup
  5920-5926   cleanup_old_recordings
  5243-5258   clear_recording
 25091-25115  clip_moment
  7956-8032   cookies_cmd
  8035-8078   cookies_datei_cmd
  4960-4966   count_trackings_for_chat
  4898-4911   decide_preferred_recorder
  6445-6592   diag
 26780-26842  einnahmen_cmd
  4859-4875   finish_recording_attempt
  5019-5021   get_all_active_trackings
  5444-5447   get_all_recordings
  4837-4840   get_archive_entry
  2542-2547   get_cookie_health
  5514-5520   get_event_log
  4882-4896   get_last_recording_attempt
  3749-3791   get_live_status
  5525-5528   get_priority_poll_interval
  4877-4880   get_recent_recording_attempts
  5449-5452   get_recording_by_id
  4167-4196   get_redis
  5914-5918   get_storage_stats
  5564-5566   get_tiktok_status_distribution
  5060-5069   get_tracking_state
  5016-5017   get_trackings_for_group
 11137-11457  handle_recording_finished
 26891-26896  hilfe_cmd
  4745-4810   init_db
  6196-6234   live
  9294-9324   live_check_worker
  4251-4298   llm_chat
  4408-4449   llm_chat_sync
  4393-4405   llm_list_models
  5473-5506   log_event
  2159-2192   log_recording_failure
  8228-8285   logs_cmd
 28933-29200  main
  6985-7008   on_ai_media
  8362-8366   on_ai_reply
  8474-8488   on_azrael_mention
  8520-8552   on_callback
 10448-10466  on_chat_migration
  8428-8441   on_link_video
  7841-7848   on_userinfo_auswahl
 19685-19791  oracle_handle
  8117-8120   pause_tracking
  5969-5974   profile_keyboard
  6149-6193   quelle
  8179-8225   quota
  9800-9874   reaper_loop
  5560-5562   record_tiktok_status
  7024-7054   recstatus
  4198-4206   redis_get_json
  4209-4215   redis_set_json
 26918-26928  report_cmd
 12715-12717  report_proxy_result
  2830-2872   resolve_tiktok_live_stream
  8123-8126   resume_tracking
 26969-27231  run_bot
 13316-13410  run_flask
  4920-4926   save_tiktok_check
  5222-5241   set_recording_file
  5024-5028   set_tracking_paused
 26876-26888  spenden_cmd
 10472-10483  split_and_send_video
  6059-6101   start
  4843-4857   start_recording_attempt
  7152-7190   stats
  5837-5891   stop_manual_recording
  8129-8176   stoprec
  7789-7819   suche_cmd
  7291-7299   summary_cmd
  8288-8359   sysres
  6594-6738   teststream
  6103-6144   tiktok
  7896-7953   topusers
  6282-6344   track
  6250-6279   track_exact
  6376-6443   tracklist
  5669-5835   trigger_manual_recording
  5148-5183   try_acquire_recording_lock
 26845-26873  unpause_cmd
  6346-6374   untrack
 26674-26717  update_cmd
  7822-7838   userinfo_cmd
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
tgprofil.py            antworten, gesehen, hilfe, nachsehen, seite_laden, seite_lesen, ziel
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
