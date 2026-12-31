# NIGHTCRAWLER — Navigationskarte

Erzeugt von `python tools/ncpatch.py map`. Nach jeder Änderung an
Routen, Slash-Commands oder Top-Level-Funktionen neu erzeugen.
Zahlen sind Zeilennummern für `ncpatch show` / `ncpatch sym`.

## Flask-Routen in bot.py (34)

```
 12747  GET              /                                                dashboard
 14295  GET              /api/abo/status                                  api_abo_status
 14276  DELETE           /api/annotations/<int:aid>                       api_annotation_delete
 13364  GET              /api/automation/status                           api_automation_status
 13386  POST             /api/automation/toggle                           api_automation_toggle
 23748  GET              /api/channel/categories                          api_channel_categories
 23754  POST             /api/channel/set                                 api_channel_set
 23597  GET              /api/channels/status                             api_channels_status
 23305  GET/DELETE       /api/clip/<fn>                                   api_clip_file
 23288  GET              /api/clips                                       api_clips
 23334  POST/DELETE      /api/clips/clear                                 api_clips_clear
 23234  GET              /api/debug/threads                               api_debug_threads
 14281  GET              /api/events                                      api_events
 13755  GET              /api/events/stream                               api_events_stream
 13601  GET              /api/health                                      api_health
 23265  POST             /api/highlights/config                           api_highlights_config
 12677  POST             /api/login                                       dashboard_login_submit
 14513  GET/POST         /api/notifications/quiet-hours                   api_quiet_hours
 13684  GET              /api/notify/status                               api_notify_status
 13695  POST             /api/notify/test                                 api_notify_test
 14349  GET              /api/proxy/heatmap                               api_proxy_heatmap
 14326  GET              /api/proxy/trend                                 api_proxy_trend
 23352  GET              /api/tts/<fn>                                    api_tts_file
 24182  GET              /api/upload_window                               api_upload_window
 13857  GET              /archive/<int:eid>/download                      archive_download
 13883  GET              /download/<int:recording_id>                     download
 13816  GET              /health                                          health
 23098  GET              /healthz                                         healthz
 12668  GET              /login                                           dashboard_login_page
 12702  GET              /logout                                          dashboard_logout
 12709  GET              /manifest.webmanifest                            pwa_manifest
 24163  GET              /overlay                                         overlay_page
 12733  GET              /pwa-icon-<variant>.png                          pwa_icon
 12719  GET              /sw.js                                           pwa_service_worker
```

## Flask-Routen in Blueprints, nc/routes/ (377)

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
  1001  GET              /api/rec/classify/<int:rec_id>                   api_rec_classify   [nc/routes/recordings.py]
  1158  GET              /api/rec/compress-candidates                     api_rec_compress_candidates   [nc/routes/recordings.py]
  1186  GET              /api/rec/orphans                                 api_rec_orphans   [nc/routes/recordings.py]
  1206  POST             /api/rec/orphans/clean                           api_rec_orphans_clean   [nc/routes/recordings.py]
   988  GET              /api/rec/quality/<int:rec_id>                    api_rec_quality   [nc/routes/recordings.py]
  1104  POST             /api/rec/retention/apply                         api_rec_retention_apply   [nc/routes/recordings.py]
  1057  POST             /api/rec/retention/preview                       api_rec_retention_preview   [nc/routes/recordings.py]
  1018  GET              /api/rec/timeline/<username>                     api_rec_timeline   [nc/routes/recordings.py]
   339  GET              /api/recording-attempts                          api_recording_attempts   [nc/routes/auskunft.py]
   656  GET/POST         /api/recordings/<int:rid>/annotations            api_recording_annotations   [nc/routes/recordings.py]
    88  GET              /api/recordings/<int:rid>/ausschnitt             api_recording_ausschnitt   [nc/routes/suche.py]
   651  POST             /api/recordings/<int:rid>/bookmark               api_recording_bookmark   [nc/routes/recordings.py]
   112  POST             /api/recordings/<int:rid>/clip                   api_recording_clip   [nc/routes/suche.py]
   133  GET              /api/recordings/<int:rid>/clip                   api_recording_clip_lage   [nc/routes/suche.py]
   699  POST             /api/recordings/<int:rid>/fingerprint            api_recording_fingerprint   [nc/routes/recordings.py]
   580  GET              /api/recordings/<int:rid>/inspect                api_recording_inspect   [nc/routes/recordings.py]
   916  POST             /api/recordings/<int:rid>/label                  api_recording_label   [nc/routes/recordings.py]
   673  GET              /api/recordings/<int:rid>/manifest               api_recording_manifest   [nc/routes/recordings.py]
   634  GET/POST/DELETE  /api/recordings/<int:rid>/notes                  api_recording_notes   [nc/routes/recordings.py]
   607  GET              /api/recordings/<int:rid>/quality                api_recording_quality   [nc/routes/recordings.py]
   890  POST             /api/recordings/<int:rid>/rating                 api_recording_rating   [nc/routes/recordings.py]
   753  POST             /api/recordings/<int:rid>/restore                api_recording_restore   [nc/routes/recordings.py]
    56  POST             /api/recordings/<int:rid>/senden                 api_recording_senden   [nc/routes/versand.py]
   849  POST             /api/recordings/<int:rid>/star                   api_recording_star   [nc/routes/recordings.py]
    69  GET              /api/recordings/<int:rid>/text                   api_recording_text   [nc/routes/suche.py]
   748  POST             /api/recordings/<int:rid>/trash                  api_recording_trash   [nc/routes/recordings.py]
   681  GET              /api/recordings/<int:rid>/waveform               api_recording_waveform   [nc/routes/recordings.py]
   470  POST             /api/recordings/<int:tracking_id>/stop           api_recording_stop   [nc/routes/recordings.py]
   933  GET              /api/recordings/by-label/<label>                 api_recordings_by_label   [nc/routes/recordings.py]
   558  GET              /api/recordings/daily                            api_recordings_daily   [nc/routes/recordings.py]
   811  POST             /api/recordings/dedup-scan                       api_dedup_scan   [nc/routes/recordings.py]
   966  GET              /api/recordings/disconnects                      api_recording_disconnects   [nc/routes/recordings.py]
   951  GET              /api/recordings/labels                           api_recordings_labels   [nc/routes/recordings.py]
   514  GET              /api/recordings/list                             api_recordings_list   [nc/routes/recordings.py]
   743  POST             /api/recordings/manual/<int:mid>/stop            api_manual_stop   [nc/routes/recordings.py]
   729  GET              /api/recordings/manual/list                      api_manual_list   [nc/routes/recordings.py]
   712  POST             /api/recordings/manual/start                     api_manual_start   [nc/routes/recordings.py]
   769  GET              /api/recordings/overview                         api_recordings_overview   [nc/routes/recordings.py]
  1385  GET              /api/recordings/session/<sid>                    api_recording_session   [nc/routes/recordings.py]
  1571  POST             /api/recordings/session/<sid>/join               api_recording_session_join   [nc/routes/recordings.py]
  1349  GET              /api/recordings/sessions                         api_recording_sessions   [nc/routes/recordings.py]
   869  GET              /api/recordings/starred                          api_recordings_starred   [nc/routes/recordings.py]
   758  GET              /api/recordings/trash                            api_trash_list   [nc/routes/recordings.py]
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
    94  GET              /api/sitzungsdateien                             api_sitzungsdateien   [nc/routes/versand.py]
   117  GET              /api/sitzungsdateien/<name>                      api_sitzungsdatei   [nc/routes/versand.py]
   126  DELETE           /api/sitzungsdateien/<name>                      api_sitzungsdatei_weg   [nc/routes/versand.py]
   141  POST             /api/sitzungsdateien/<name>/senden               api_sitzungsdatei_senden   [nc/routes/versand.py]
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
    69  POST             /api/versand/jetzt                               api_versand_jetzt   [nc/routes/versand.py]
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

## Top-Level-Symbole in telegramversand.py (14 Funktionen)

```
   534-537    _fehler_meldung
   638-666    _nachteilen
   669-699    _neu_kodiert
   540-607    _teile_bereiten
   484-511    _teile_freigeben
   466-481    _teile_holen
   381-449    _teile_senden
   610-635    _teilen_oder_reparieren
   127-139    _wartezeit
   142-143    _zu_gross
    63-78     konfiguriere
   296-378    split_and_send_video
    88-104    strom
   514-531    teil_pause_s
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

## Top-Level-Symbole in bot.py (725 Funktionen, 4 Klassen)

```
 29256-29278  _abbruch_datenbank_unlesbar
 11631-11634  _ablauf_aus_cmd
  3236-3237   _abo_key
  3257-3275   _abo_probe_dump
 29518-29534  _abschied_wachen
 29537-29555  _abschluss
 29399-29436  _absturz_reste_sichern
 19175-19184  _ad_allowlist
 20205-20211  _agent_for
 20214-20230  _ai_telemetry
 20860-20878  _alert
 24609-24652  _alert_monitor_loop
 21606-21663  _alte_beilagen_einsammeln
  3337-3340   _angemeldet
  9732-9750   _anmeldung_pruefen
 25060-25122  _announce_loop
  4307-4317   _anthropic_key
  4320-4322   _anthropic_model
 12175-12178  _arg_int
  3228-3233   _as_dict
 28920-28929  _async_exc_handler
 21083-21105  _audio_tap_cmd
 22181-22240  _audio_tap_melden
 21119-21143  _audio_tap_sammler
 25401-25441  _aufnahme_an_server
 11463-11505  _aufnahme_beim_stopp_sichern
 21548-21569  _aufnahme_chat_ausklang
 21529-21545  _aufnahme_chat_beginnen
 21691-21712  _aufnahme_chat_dienst
 21922-21994  _aufnahme_chat_einarbeiten
 21524-21526  _aufnahme_chat_modus
 21715-21770  _aufnahme_chat_nachtrag
 21572-21603  _aufnahme_chat_vormerken
 21682-21688  _aufnahme_chat_wecken
 11624-11628  _aufnahme_datei
 28031-28033  _aufnahme_deckel
 21773-21799  _aufnahme_fertigmachen
 25309-25384  _aufnahme_nach_discord
  1939-1960   _aufnahme_nachbereiten
 11508-11526  _aufnahme_platz_frei
  1679-1694   _aufnahme_senden
 11538-11621  _aufnahme_stall_waechter
 11637-11681  _aufnahme_uebergeben
 11355-11419  _aufnahme_verteilen
 25032-25057  _aufnahmefenster_loop
 29365-29396  _aufnahmen_abschliessen
 29281-29344  _aufraeumen
 19160-19172  _aussprechen
 12467-12536  _auth_cookie
 12421-12463  _auth_guard
  2473-2478   _auto_on
 22929-22955  _auto_restream_loop
 16263-16296  _avatar_figur_anwenden
 15862-15875  _avatar_figur_melden
 16225-16260  _avatar_figur_tauschen
 15817-15859  _avatar_frames_laden
 15878-15916  _avatar_mund_laden
 15919-15935  _avatar_mundlage
  1349-1366   _avatar_pfade
 15938-15952  _avatar_satz_fehlt
 16030-16043  _avatar_satz_holen
 16020-16027  _avatar_satz_kennung
 15955-16017  _avatar_satz_laden
 26349-26352  _azrael_angesprochen
 19210-19223  _azrael_brain_kontext
 26517-26537  _azrael_broadcast_reply
 26300-26331  _azrael_chat_reply
 26272-26297  _azrael_chat_should_reply
 26430-26432  _azrael_gate_cfg
  4863-4879   _azrael_ki
 20233-20247  _azrael_live_state
  4882-4905   _azrael_lokal
 24046-24060  _azrael_overlay_state
 20289-20297  _azrael_persona_kern
 20766-20823  _azrael_proactive_loop
 26334-26346  _azrael_quote
 20060-20099  _azrael_reaction_to_chats
 26435-26442  _azrael_reply_all_chats
  4908-4923   _azrael_schweigt_melden
 26259-26269  _azrael_self_names
 26513-26514  _azrael_send_to
 15778-15814  _azrael_spricht
 16425-16438  _azrael_stimme_stumm
 20253-20286  _azrael_system
 24734-24737  _backup_active
 24815-24828  _backup_loop
  6280-6303   _betreiber_pruefen
 28124-28128  _betrieb
 28993-29002  _brain_crowdsec_snap
 29161-29164  _brain_db_health
 27322-27362  _brain_fragen
 24530-24539  _brain_growth_loop
 12876-12903  _brain_growth_snapshot
  3144-3178   _brain_hint_delay
 29065-29100  _brain_moderation_snap
  7568-7596   _brain_notify
 29167-29189  _brain_recording_snap
 29005-29062  _brain_restream_health
 29192-29205  _brain_tiktok_status_snap
 13730-13751  _browser_push
 15406-15415  _bruecke_leinwand
 16506-16510  _build_restream_cmd
  6306-6333   _can_stop_tracking
  2584-2606   _capture_set_cookies
 14379-14382  _cfg_get
 14385-14387  _cfg_set
 23705-23744  _channel_set_all
 26372-26375  _chat_antworten
 26355-26369  _chat_azrael
 14822-14825  _chat_connected
 14828-14844  _chat_disconnected
 21676-21679  _chat_einarbeiten_async
 20495-20515  _chat_hype
 10805-10835  _chat_is_forum
 26394-26424  _chat_ki_einstufen
 21490-21518  _chat_listener_abbauen
 20518-20530  _chat_meme_pruefen
 11018-11053  _chat_migriert
 11056-11057  _chat_migriert_async
 14858-14860  _chat_sanitize
 26472-26504  _chat_senden
 26507-26510  _chat_senden_ok
 14807-14819  _chat_stat
  4735-4747   _check_ai_models_sync
 13071-13114  _classify_pool_anonymity
   967-989    _claude_chat_sync_metered
 12220-12226  _client_ip
 25898-25912  _clip_chat_ass
 25206-25252  _clip_prune
 25255-25265  _clip_recfile_for
 25804-25886  _clip_schneiden
 25915-25921  _clip_should_velocity
 25468-25554  _clip_to_discord
 21883-21888  _clips_abwarten
  4517-4526   _close_ai_session
 26568-26577  _cohost_broadcast
 26553-26554  _cohost_cfg
 26605-26617  _cohost_fire_highlight
 26557-26565  _cohost_gate
 26580-26602  _cohost_highlight
  7983-8044   _cookie_alarm_loop
  2674-2675   _cookie_autofetch_info
  2658-2662   _cookie_autorefresh_info
 28590-28612  _cookie_bezug_loop
 28615-28640  _cookie_bezug_runde
  2561-2565   _cookie_header
 12229-12234  _cookie_sicher
  2687-2701   _cookies_selbst_holen
  5013-5015   _create_index_safe
  7886-7896   _daily_summary_loop
  3817-3842   _darf_ytdlp_nachschlagen
 13898-13919  _dashboard_adresse
 12249-12253  _dashboard_hostnamen
  1794-1824   _dashboard_trackings_umziehen
 25889-25895  _datei_weg
 24583-24606  _db_maintenance_loop
  7784-7831   _db_vacuum_loop
 13922-13931  _deck_intern_url
  2151-2162   _diag_path_owner
 20585-20630  _director_finalize
 22171-22178  _director_for
 20534-20582  _director_mark
 25706-25709  _disc_state_get
 25712-25727  _disc_state_set
 25387-25398  _discord_aufnahme_gilden
 24511-24520  _discord_bot_starten
 24474-24485  _discord_einladung_merken
 24523-24527  _discord_invite
 24488-24508  _discord_kontext
 25667-25703  _discord_live_thread
 20826-20832  _discord_notify
 24446-24471  _discord_ops_alert
 25565-25663  _discord_post_user
 25125-25131  _discord_stop
 25444-25465  _discord_summe
  7899-7980   _disk_alarm_loop
 28461-28512  _disk_autoclean
 28776-28789  _disk_guard_loop
 15757-15764  _drossel_hoeher
 15753-15754  _drossel_stufe
 15767-15775  _drossel_zuruecksetzen
 14100-14102  _dump_all_threads
 28131-28145  _einstellungen_startzeile
  9837-9848   _ende_belegt
  2733-2814   _ensure_cookie_file_netscape
 10906-10909  _ensure_notify_topic
 13221-13258  _ensure_proxy_ready
 10845-10868  _ensure_topic
   804-806    _env_int
   809-811    _env_int_range
 20851-20857  _event_webhook
 14605-14618  _evolution_loop
  7075-7109   _extract_file_payload
  1776-1791   _fanout_ziele
 29558-29623  _fatal_vom_botteil
 28036-28051  _fd_grenze_anheben
  5738-5748   _fehler_text
 12166-12172  _feld_falsch_handler
 12970-12988  _fetch_proxy_list
 21459-21487  _fetch_tiktok_room_id
   891-894    _ff_cmd
 21896-21919  _ffprobe_masse
 15681-15697  _fifo_schreiber_wecken
 15469-15474  _find_chromium
  4228-4230   _find_external_recorder
  2877-2879   _find_stream_urls
 14428-14453  _fire_webhooks
  9077-9087   _fork_safe
  1000-1013   _freeai_chat_sync_metered
  8227-8232   _fundclip_in_den_chat
  8207-8224   _fundclip_knopf
  8197-8204   _fundclip_senden
 20116-20123  _gesprochen_notieren
  4505-4514   _get_ai_session
  8904-8945   _get_live_info
  3657-3664   _get_resolve_semaphore
  9972-10406  _handle_single_tracking
 28245-28247  _hb
 28250-28267  _hb_while
 23219-23230  _healthz_fuer_aufrufer
 28291-28319  _heap_zurueckgeben
 12540-12557  _herkunft_guard
 14872-14874  _highlight_cfg
 14877-14906  _highlight_observe
 13934-13944  _htmlov_basis_url
 15541-15549  _htmlov_bild_schreiben
 15510-15538  _htmlov_dauerbrowser
 15489-15507  _htmlov_screenshot_cmd
 15477-15486  _htmlov_url
 21145-21155  _httpx_proxy
 14461-14473  _in_quiet_hours
 29220-29234  _init_db_oder_abbruch
 30231-30262  _install_fast_eventloop
 14105-14121  _install_faulthandler
 22975-22984  _intel_ensure_schema
 23063-23094  _intel_index_loop
 22996-23013  _intel_index_one
 23029-23060  _intel_index_runde
 22987-22993  _intel_semantic
  6258-6278   _is_authorized
  9444-9465   _is_dead
  2373-2380   _is_process_running
  7598-7605   _is_quiet_hours
  1502-1511   _is_upload_window
  5550-5565   _iso
 12237-12246  _ist_lokal
 26449-26450  _ist_orakel_befehl
 12149-12162  _json_error_handler
  6532-6543   _kein_handle_text
  4579-4598   _ki_nach_deckwahl
  4656-4665   _ki_rueckfall_melden
  9319-9326   _kick_cluster_gefunden
  9254-9316   _kick_cluster_weiter
  7647-7689   _kick_follower_count
  7631-7634   _kick_slug
  9224-9251   _kick_ws_pause
 29208-29217  _kickmod_boot
 12606-12623  _koerper_guard
 23940-23951  _kokoro_melden
 23954-23968  _kokoro_sagen
  9753-9774   _konten_pflegen
  3366-3386   _konto_fragen
  9777-9789   _konto_suchen
  9792-9820   _konto_umgezogen
  6519-6529   _kontolage_nachsehen
 28556-28559  _lagebild_discord_aufnahme
 28569-28573  _lagebild_kick_chat
 28562-28566  _lagebild_overlay
 28576-28578  _lagebild_spendenziel
 28543-28553  _lagebild_upload
 14490-14492  _latest_popularity
  2307-2316   _laufstand
 28731-28773  _laufstand_loop
 28168-28207  _leistung_erheben
 22677-22691  _leitungswacht_loop
  8788-8818   _link_video_senden
  9680-9691   _live_check_frist_melden
  9919-9949   _live_ende_global
 10958-10961  _live_melden
 10964-10987  _live_meldung_zustellen
  3291-3306   _live_ohne_stream
 22584-22633  _live_react_loop
 22243-22567  _live_react_worker
  9698-9716   _live_sammel_loop
  9719-9729   _live_sammeln
  9851-9854   _live_seit
  9952-9969   _live_sitzung_fortsetzen
  4064-4190   _live_status_aufloesen
 20102-20113  _live_transcript_push
 22569-22582  _live_users
 20691-20763  _living_title_loop
 24740-24812  _local_backup_scan
  5464-5493   _lock_update
 12122-12145  _log_5xx
 28210-28242  _log_schleuse_pruefen
   881-888    _log_sicher
 16518-16530  _looks_like_codec_err
 16513-16515  _looks_like_source_expired
  9163-9172   _loop_erholt
  9129-9160   _loop_fehler
 14124-14133  _loop_heartbeat
 27942-27975  _loop_lag_monitor
 27989-28009  _loop_stockung_melden
 28012-28022  _loop_takt_starten
 14136-14209  _loop_watchdog_thread
 19996-20013  _loyalty_add
 19987-19993  _loyalty_get
 20016-20024  _loyalty_top
  5849-5868   _manual_status
  5932-5944   _manuell_fortsetzen
  5878-5881   _manuell_gesperrt
  5884-5929   _manuell_uebergeben
  9467-9468   _mark_dead
 13441-13457  _marketing_loop
 26453-26469  _maybe_handle_command
 28875-28899  _maybe_hype_clip
 25175-25203  _meme_klassifizieren
 21802-21804  _meme_reel_an
 21807-21880  _meme_zusammenschnitt
  5000-5005   _migrate_columns
 26381-26391  _mod_gescheitert
 26682-26693  _mod_is_exempt
 29237-29253  _mod_schalter_laden
 26696-26701  _mod_warn_first
 14647-14666  _modlog
 14630-14644  _modlog_schreiben
  1152-1154   _multistream_targets
 29439-29479  _nachlauf_nachholen
  1730-1731   _nachlauf_pfad
  1734-1743   _nachlauf_vermerk
  3845-3881   _nachschlag_ytdlp
  9090-9091   _nc_create_subprocess_exec
  9094-9095   _nc_create_subprocess_shell
 27416-27425  _neustart_hinweis
 13555-13572  _news_loop
 14689-14691  _normalize_ingest
  3075-3092   _note_check_duration
 10900-10903  _notify_topic_name
  4601-4606   _nur_free
  4609-4613   _nur_free_sync
  4616-4653   _nur_lokal_sync
  9891-9896   _nur_melden
  3282-3288   _offline_ergebnis
 11740-11762  _offline_melden
  9908-9916   _offline_text
  3884-3907   _ohne_url_melden
 20138-20146  _oracle_memories
 20445-20479  _oracle_memorize
 20149-20162  _oracle_persona
 20131-20135  _oracle_recent_text
 15104-15105  _ov_atomic_write
 15095-15097  _ov_bar
 19097-19109  _ov_clip_text
 15100-15101  _ov_oneline
 15194-15255  _overlay_kanalweit
 24095-24156  _overlay_push
 15423-15466  _overlay_render_size
 15258-15285  _overlay_sendebild_schreiben
 14758-14762  _overlay_session_reset
 24062-24064  _overlay_src_ok
 15114-15126  _overlay_takt
 19190-19207  _own_invites
 20942-20957  _parakeet_melden
 15418-15420  _parse_size
 16490-16499  _pause_avatar_feeder
  8425-8458   _pause_resume_cmd
 16046-16050  _pause_ruht
  2612-2656   _persist_refreshed_cookies
  2515-2547   _pick_checked_pull_proxy
 12303-12318  _pin_auth_value
 12410-12411  _pin_clear_fail
 12374-12377  _pin_global_gesperrt
 12324-12335  _pin_hmac_schluessel
 12380-12387  _pin_locked
 12390-12407  _pin_note_fail
 12338-12362  _pin_ok
 23842-23867  _piper_pick_model
 23971-24040  _piper_say
 14390-14425  _post_json_threaded
  9857-9860   _privat_aufnehmen
  9899-9905   _privat_text
  9880-9888   _private_laden
  9866-9877   _private_sichern
 15385-15403  _probe_video_size
  2401-2418   _proc_is_recorder
  7849-7860   _protokoll_loop
  7834-7846   _protokolle_kuerzen
 13190-13218  _proxy_pool_refresh_loop
  2481-2512   _proxy_report_recording
 10545-10631  _pruef_runde
 10504-10542  _pruefstand_melden
 28075-28086  _pruefung_verworfen
 14090-14092  _prune_stall_dumps
  2678-2684   _pull_proxy_still
 20836-20848  _push_notify
 12626-12628  _pwa_dir
 13039-13056  _quick_validate_proxy
 14456-14458  _quiet_hours_config
 12569-12602  _rate_guard
  4049-4057   _raum_statt_konto
  3309-3334   _raumsperre_fragen
 19957-19963  _react_warn
  8992-9031   _reap_proc
 12256-12272  _rebinding_melden
 11285-11352  _rec_auto_abschalten
 11232-11282  _rec_frueh_getrennt
 11097-11177  _rec_kategorie_melden
 11180-11229  _rec_totstreak_fortschreiben
  3115-3137   _record_check_outcome
   876-878    _redact_stream_urls
 13117-13187  _refresh_proxy_pool
  2922-2982   _resolve_via_html
  3537-3634   _resolve_via_webcast_api_v2
  3702-3793   _resolve_via_ytdlp
 25987-26080  _resolve_youtube_ingest
  2888-2909   _resolver_stumm
  7382-7411   _reste_entfernen
 14741-14752  _restream_active_sources
 16053-16209  _restream_avatar_feeder_start
 16212-16222  _restream_avatar_feeder_stop
 21997-22135  _restream_chat_guardian
 14909-15003  _restream_chat_push
 15080-15090  _restream_chat_push_async
 15700-15717  _restream_chatbild_start
 29103-29158  _restream_durchreicher
 16472-16487  _restream_fueller_cmd
 15552-15678  _restream_html_overlay_start
 15720-15740  _restream_html_overlay_stop
 22913-22926  _restream_liste_abgleichen
 14700-14723  _restream_overlay_files
 22636-22671  _restream_platform_state
 22864-22907  _restream_resume_after_restart
 15034-15051  _restream_soll_schreiben
 15054-15077  _restream_status_schreiben
 16348-16422  _restream_tts_enqueue_wav
 15331-15379  _restream_tts_feeder
 15328-15329  _restream_tts_fifo_path
 16299-16330  _restream_tts_start
 16332-16346  _restream_tts_stop
 22694-22861  _restream_verify_loop
 24705-24717  _retention_loop
 24699-24702  _retention_scan
  3239-3241   _room_is_abo
  7112-7271   _run_ai_call
 14232-14245  _run_async_from_flask
 30220-30228  _run_selfcheck_and_exit
 24720-24731  _s3_client
  9500-9553   _safe_send
  9577-9639   _safe_send_eins
  5812-5828   _sample_net_throughput
 30200-30217  _sc_bericht
 30141-30197  _sc_dienste
 30048-30138  _sc_ki_und_stimme
 29999-30045  _sc_umgebung
  3181-3214   _schedule_next_check
 24655-24696  _scheduler_loop
  5008-5010   _schema_pk
 14265-14270  _scraper_session
 13627-13667  _sec_headers
  2872-2874   _select_stream_from_data_section
 29903-29996  _selfcheck
 10912-10946  _send_live_notice
 14248-14262  _sendeverbot
  1525-1529   _should_defer_upload
 25268-25306  _shrink_for_discord
 12631-12664  _sicheres_ziel
 24542-24580  _sicherheits_erinnerung_loop
  3354-3363   _sicht_klaeren
 28796-28813  _sign_health_check
 28816-28835  _sign_health_loop
  5568-5598   _sitzung_bestimmen
 23199-23212  _sparen_lage
  9107-9118   _spawn
 30655-30685  _spawn_from_flask
 28089-28095  _speicher_maps
 28098-28113  _speicher_pflegen
  3343-3351   _sperre_merken
  5538-5547   _staffel_eintragen
 11684-11715  _staffel_waechter
 29482-29502  _start_aufraeumen
 21157-21456  _start_chat_listener
 28054-28072  _start_gesperrt
 14212-14229  _start_loop_watchdog
 13503-13552  _stats_loop
 13482-13485  _stats_output_path
 13488-13500  _stats_write
 23927-23937  _stimme_laenge
 23879-23893  _stimme_saubern
 23900-23924  _stimme_schon_gesagt
 29347-29362  _stopp_einleiten
 10485-10501  _storage_cleanup_loop
 28855-28862  _story_for
  4252-4258   _stream_url_expiry
  4260-4265   _stream_url_ttl
 11718-11737  _stream_vorbei
 19142-19149  _streamer_persona_get
 24837-24997  _system_backup
 25006-25029  _system_backup_loop
  7863-7883   _taeglich
 14050-14068  _task_auf_bot_schleife
 27590-27606  _telegram_befehlsmenue
  9175-9221   _telegram_polling_fehler
 27622-27657  _telegram_starten
  1746-1773   _telegram_ziele
 12991-13030  _test_proxy
 13413-13429  _testpush_resolve_live
 21891-21893  _text_schreiben
  9563-9574   _tg_abgelehnt_melden
  8755-8763   _tg_botname
  9556-9560   _tg_html_modus
  8713-8752   _tg_ki_dialog
 11005-11015  _tg_migriert_laden
 11001-11002  _tg_migriert_pfad
  9470-9492   _tg_sprache_setzen
 10774-10784  _tg_topics_load_into_mem
 10771-10772  _tg_topics_path
 10786-10793  _tg_topics_save
  9823-9834   _thema_umbenennen
  3513-3530   _tiktok_holen
  3533-3534   _tiktok_umleitung
 20636-20664  _titel_setzen
 20667-20688  _titel_verteilen
 12275-12285  _token_ok
 10871-10887  _topic_anlegen
 10796-10803  _topic_forget
  6645-6664   _track_name_pruefen
 14476-14487  _tracking_max_duration
  5278-5292   _tracking_remove_cleanup
  5309-5321   _tracking_resume_cleanup
  2209-2232   _try_attach_file_handler
 23869-23877  _tts_cleanup
 28515-28535  _tunnel_lage
 28676-28728  _tunnel_wacht_loop
 23370-23421  _twitch_channel_status
 26787-26841  _twitch_chat_loop
 25733-25746  _twitch_clip_versuchen
 26752-26768  _twitch_ereignis
 26628-26674  _twitch_eventsub_loop
 26735-26749  _twitch_kanal
 26771-26784  _twitch_lesen
 26723-26732  _twitch_zugang
 27428-27468  _update_lauf
 27411-27413  _update_neustart
  1615-1638   _upload_der_gruppe_sagen
  1645-1646   _upload_halten
  1892-1902   _upload_jetzt
  1649-1656   _upload_loslassen
  1707-1727   _upload_nach_neustart
  1591-1604   _upload_nachreihen
  1905-1936   _upload_queue_abarbeiten
  1561-1589   _upload_queue_add
  1842-1850   _upload_queue_count
  1963-2018   _upload_queue_eintrag
  1531-1535   _upload_queue_load
  2021-2056   _upload_queue_nachher
  1521-1523   _upload_queue_path
  1827-1831   _upload_queue_remove
  1555-1559   _upload_queue_save
  1538-1553   _upload_queue_schreibbar
  1834-1840   _upload_queue_update
 11422-11460  _upload_rest_sichern
  1607-1612   _upload_rest_text
  1884-1889   _upload_schlange_wecken
  1659-1668   _upload_unterwegs
  1671-1676   _upload_vorgemerkt
  1697-1704   _upload_warteliste_oder_grund
  1852-1878   _upload_window_loop
  8965-8972   _uptime_s
 14677-14686  _url_host
  3910-4001   _url_nachschlag
   960-964    _usage_record_claude
  8177-8181   _userinfo_antwort
  8184-8194   _userinfo_wissen
 28968-28990  _v37_pause_source
 28932-28942  _v37_restream_restart
 28945-28965  _v37_unpause_source
  9393-9437   _verbindung_verloren
  7729-7773   _viewer_sample_loop
  5601-5615   _volltext_ablegen
 12414-12417  _wants_html
  8975-8989   _warn_empty_env
 28322-28447  _watchdog_loop
 26231-26239  _wchat_thank_ok
  3431-3510   _webcast_holen
 28643-28673  _werkzeug_wacht_loop
 20883-20921  _whisper_get_model
  9066-9074   _whisper_native_section
 19944-19950  _whisper_pool
 21047-21081  _whisper_segments
 20923-20939  _whisper_stumm
 20960-21044  _whisper_transcribe
  3389-3422   _wirklich_offline
 15167-15191  _write_restream_overlay
 15129-15164  _write_restream_overlay_async
 27000-27045  _youtube_api_chat_loop
 23424-23518  _youtube_api_status
 23521-23593  _youtube_channel_status
 27048-27202  _youtube_chat_loop
 25749-25774  _youtube_clip_versuchen
 26086-26099  _youtube_restream_autoconfig
 26102-26126  _youtube_restream_autoconfig_inner
 26196-26228  _youtube_send
 23661-23702  _youtube_set_channel
 26129-26163  _yt_access_token
 25955-25984  _yt_api_get
 26908-26930  _yt_api_nachricht
 26886-26905  _yt_bezahlt
 26936-26997  _yt_chat_lesen
 26166-26184  _yt_live_chat_id
 26868-26870  _yt_loeschen
 26844-26855  _yt_moderieren
 26876-26883  _yt_seit
 26192-26193  _yt_sendrate_cfg
 26858-26865  _yt_timeout
  3681-3682   _ytdlp_detect_available
  3697-3699   _ytdlp_einzeln
  3684-3695   _ytdlp_note_result
 14095-14097  _zombie_child_count
  7692-7726   _zuschauer_holen
 28148-28165  _zustand_kennzahlen
  8838-8862   about
  5191-5195   add_ai_log_entry
  5623-5720   add_recording
  5247-5270   add_tracking
  7274-7307   ai
  4756-4855   ai_chat
  4955-4965   ai_history_append
  4967-4972   ai_history_clear
  4944-4953   ai_history_load
  4929-4942   ai_rate_limit_check
  7336-7344   aireset
 20300-20330  azrael_chat
 27207-27310  brain_cmd
  4268-4273   build_recording_cmd
  5273-5276   bulk_add_trackings
  8047-8111   bulkadd
 10634-10754  check_all_trackings
  5324-5336   claim_live_transition
 19226-19876  class KickModerator
 16533-18977  class RestreamManager
  5496-5497   class _AufnahmeLockVerloren
  9329-9390   class _KickClusterSuche
 13301-13343  classify_proxy_anonymity
  7414-7474   cleanup
  6199-6205   cleanup_old_recordings
  5521-5536   clear_recording
 25777-25801  clip_moment
  8295-8376   cookies_cmd
  8379-8422   cookies_datei_cmd
  5238-5244   count_trackings_for_chat
  5176-5189   decide_preferred_recorder
  6770-6917   diag
 27471-27533  einnahmen_cmd
  5137-5153   finish_recording_attempt
  5297-5299   get_all_active_trackings
  5722-5725   get_all_recordings
  5115-5118   get_archive_entry
  2718-2723   get_cookie_health
  5792-5798   get_event_log
  5160-5174   get_last_recording_attempt
  4004-4046   get_live_status
  5803-5806   get_priority_poll_interval
  5155-5158   get_recent_recording_attempts
  5727-5730   get_recording_by_id
  4445-4474   get_redis
  6193-6197   get_storage_stats
  5842-5844   get_tiktok_status_distribution
  5338-5347   get_tracking_state
  5294-5295   get_trackings_for_group
 11765-12088  handle_recording_finished
 27582-27587  hilfe_cmd
  5023-5088   init_db
  6470-6517   live
  9642-9672   live_check_worker
  4529-4576   llm_chat
  4686-4727   llm_chat_sync
  4671-4683   llm_list_models
  5751-5784   log_event
  2335-2368   log_recording_failure
  8572-8629   logs_cmd
 29626-29893  main
  7310-7333   on_ai_media
  8706-8710   on_ai_reply
  8821-8835   on_azrael_mention
  8867-8899   on_callback
 11060-11078  on_chat_migration
  8772-8785   on_link_video
  8167-8174   on_userinfo_auswahl
 20336-20442  oracle_handle
  8461-8464   pause_tracking
  6248-6253   profile_keyboard
  6423-6467   quelle
  8523-8569   quota
 10408-10482  reaper_loop
  5838-5840   record_tiktok_status
  7349-7379   recstatus
  4476-4484   redis_get_json
  4487-4493   redis_set_json
 27609-27619  report_cmd
 13346-13348  report_proxy_result
  2985-3027   resolve_tiktok_live_stream
  8467-8470   resume_tracking
 27660-27922  run_bot
 13947-14041  run_flask
  5198-5204   save_tiktok_check
  5500-5519   set_recording_file
  5302-5306   set_tracking_paused
 27567-27579  spenden_cmd
 11084-11095  split_and_send_video
  6338-6380   start
  5121-5135   start_recording_attempt
  7477-7515   stats
  6116-6170   stop_manual_recording
  8473-8520   stoprec
  8114-8145   suche_cmd
  7616-7624   summary_cmd
  8632-8703   sysres
  6919-7063   teststream
  6382-6418   tiktok
  8235-8292   topusers
  6578-6642   track
  6546-6575   track_exact
  6696-6768   tracklist
  5947-6114   trigger_manual_recording
  5426-5461   try_acquire_recording_lock
 27536-27564  unpause_cmd
  6666-6694   untrack
 27365-27408  update_cmd
  8148-8164   userinfo_cmd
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
aufnahmesitzung.py     abdeckung, angleich_cmd, aus_zieldatei, braucht_angleich, concat_cmd, concat_liste, gehoert_dazu, ist_zieldatei, join_reste, luecken, probe_cmd, sekunden, sitzung_id, takt_cmd, teildatei, tonformat, zeitbasis, zieldatei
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
discordaufnahme.py     abhilfe, an, an_alle, beschriftung, hochladen, teilen, vorab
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
uploadschlange.py      angekommen, beiseite, class SchlangeUnlesbar, faellig, ging_voran, gleicher, lesen, nach_versuch, nur_fehlende, pause_s, unterbrochen, zeile
usage.py               configure, estimate_tokens, flush, record, snapshot
util.py                datei_in
version.py             build_stamp, changelog, current, latest, summary_line
videosteckbrief.py     lesen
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
