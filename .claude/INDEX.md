# NIGHTCRAWLER — Navigationskarte

Erzeugt von `python tools/ncpatch.py map`. Nach jeder Änderung an
Routen, Slash-Commands oder Top-Level-Funktionen neu erzeugen.
Zahlen sind Zeilennummern für `ncpatch show` / `ncpatch sym`.

## Flask-Routen in bot.py (34)

```
 11564  GET              /                                                dashboard
 13082  GET              /api/abo/status                                  api_abo_status
 13063  DELETE           /api/annotations/<int:aid>                       api_annotation_delete
 12181  GET              /api/automation/status                           api_automation_status
 12203  POST             /api/automation/toggle                           api_automation_toggle
 22353  GET              /api/channel/categories                          api_channel_categories
 22359  POST             /api/channel/set                                 api_channel_set
 22206  GET              /api/channels/status                             api_channels_status
 21908  GET/DELETE       /api/clip/<fn>                                   api_clip_file
 21891  GET              /api/clips                                       api_clips
 21937  POST/DELETE      /api/clips/clear                                 api_clips_clear
 21837  GET              /api/debug/threads                               api_debug_threads
 13068  GET              /api/events                                      api_events
 12559  GET              /api/events/stream                               api_events_stream
 12418  GET              /api/health                                      api_health
 21868  POST             /api/highlights/config                           api_highlights_config
 11494  POST             /api/login                                       dashboard_login_submit
 13300  GET/POST         /api/notifications/quiet-hours                   api_quiet_hours
 12488  GET              /api/notify/status                               api_notify_status
 12499  POST             /api/notify/test                                 api_notify_test
 13136  GET              /api/proxy/heatmap                               api_proxy_heatmap
 13113  GET              /api/proxy/trend                                 api_proxy_trend
 21955  GET              /api/tts/<fn>                                    api_tts_file
 22780  GET              /api/upload_window                               api_upload_window
 12661  GET              /archive/<int:eid>/download                      archive_download
 12687  GET              /download/<int:recording_id>                     download
 12620  GET              /health                                          health
 21706  GET              /healthz                                         healthz
 11485  GET              /login                                           dashboard_login_page
 11519  GET              /logout                                          dashboard_logout
 11526  GET              /manifest.webmanifest                            pwa_manifest
 22761  GET              /overlay                                         overlay_page
 11550  GET              /pwa-icon-<variant>.png                          pwa_icon
 11536  GET              /sw.js                                           pwa_service_worker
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
   260  GET/POST         /api/auto-archive-rules                          api_archive_rules   [nc/routes/wartung.py]
   285  DELETE           /api/auto-archive-rules/<int:rule_id>            api_archive_rule_delete   [nc/routes/wartung.py]
   290  POST             /api/auto-archive-rules/run                      api_archive_rules_run   [nc/routes/wartung.py]
   164  GET              /api/azrael/agents                               api_azrael_agents   [nc/routes/azrael.py]
   100  POST             /api/azrael/ask                                  api_azrael_ask   [nc/routes/azrael.py]
   224  GET/POST         /api/azrael/context                              api_azrael_context   [nc/routes/azrael.py]
   121  GET              /api/azrael/core                                 api_azrael_core   [nc/routes/azrael.py]
   344  POST             /api/azrael/live_pause                           api_azrael_live_pause   [nc/routes/azrael.py]
   330  GET              /api/azrael/live_status                          api_azrael_live_status   [nc/routes/azrael.py]
   352  POST             /api/azrael/live_test                            api_azrael_live_test   [nc/routes/azrael.py]
   175  GET              /api/azrael/memories                             api_azrael_memories   [nc/routes/azrael.py]
   420  POST             /api/azrael/persona                              api_azrael_persona_set   [nc/routes/azrael.py]
   411  GET              /api/azrael/personas                             api_azrael_personas   [nc/routes/azrael.py]
   316  GET              /api/azrael/piper_status                         api_azrael_piper_status   [nc/routes/azrael.py]
   191  POST             /api/azrael/react                                api_azrael_react   [nc/routes/azrael.py]
   233  GET              /api/azrael/reaction                             api_azrael_reaction   [nc/routes/azrael.py]
   245  GET              /api/azrael/reactions                            api_azrael_reactions   [nc/routes/azrael.py]
   375  GET              /api/azrael/transcript                           api_azrael_transcript   [nc/routes/azrael.py]
   283  POST             /api/azrael/tts_test                             api_azrael_tts_test   [nc/routes/azrael.py]
   269  GET              /api/azrael/voices                               api_azrael_voices   [nc/routes/azrael.py]
   382  GET/POST         /api/azrael/whisper_model                        api_azrael_whisper_model   [nc/routes/azrael.py]
   344  GET              /api/backoff-watch                               api_backoff_watch   [nc/routes/beobachtung.py]
   252  POST             /api/backup/run                                  api_backup_run   [nc/routes/wartung.py]
   218  GET              /api/backup/status                               api_backup_status   [nc/routes/wartung.py]
   201  POST             /api/backup/system                               api_backup_system   [nc/routes/wartung.py]
   399  GET              /api/bandwidth/live                              api_bandwidth_live   [nc/routes/auskunft.py]
   533  GET              /api/beobachtung/dienste                         api_beobachtung_dienste   [nc/routes/beobachtung.py]
   526  GET              /api/beobachtung/lage                            api_beobachtung_lage   [nc/routes/beobachtung.py]
   548  POST             /api/beobachtung/steuern                         api_beobachtung_steuern   [nc/routes/beobachtung.py]
   376  GET              /api/bookmarks                                   api_bookmarks_list   [nc/routes/auskunft.py]
   198  GET              /api/brain                                       api_brain   [nc/routes/brain.py]
   131  GET              /api/brain/alarms                                api_brain_alarms   [nc/routes/brain.py]
   116  GET              /api/brain/creator                               api_brain_creator   [nc/routes/brain.py]
    93  GET              /api/brain/graph                                 api_brain_graph   [nc/routes/brain.py]
   158  GET              /api/brain/growth                                api_brain_growth   [nc/routes/brain.py]
    80  GET              /api/brain/health                                api_brain_health   [nc/routes/brain.py]
    82  POST             /api/chat/send                                   api_chat_send   [nc/routes/chat.py]
    54  GET              /api/chat/send_status                            api_chat_send_status   [nc/routes/chat.py]
   174  GET              /api/checks                                      api_checks   [nc/routes/auskunft.py]
    39  GET              /api/cohost                                      api_cohost   [nc/routes/cohost.py]
    51  POST             /api/cohost/config                               api_cohost_config   [nc/routes/cohost.py]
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
   848  GET              /api/ki/wahl                                     api_ki_wahl   [nc/routes/ai.py]
   857  POST             /api/ki/wahl                                     api_ki_wahl_setzen   [nc/routes/ai.py]
   225  GET              /api/kick/channel                                api_kick_channel   [nc/routes/kick.py]
   247  POST             /api/kick/channel                                api_kick_channel_set   [nc/routes/kick.py]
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
   252  POST             /api/kickmod/say                                 api_kickmod_say   [nc/routes/kickmod.py]
   222  POST             /api/kickmod/start                               api_kickmod_start   [nc/routes/kickmod.py]
    83  GET              /api/kickmod/status                              api_kickmod_status   [nc/routes/kickmod.py]
   236  POST             /api/kickmod/stop                                api_kickmod_stop   [nc/routes/kickmod.py]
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
   258  GET              /api/ops/audit                                   api_ops_audit   [nc/routes/ops.py]
   325  GET              /api/ops/db-stats                                api_ops_db_stats   [nc/routes/ops.py]
   353  GET              /api/ops/disk-breakdown                          api_ops_disk_breakdown   [nc/routes/ops.py]
   204  GET              /api/ops/errors                                  api_ops_errors   [nc/routes/ops.py]
   271  GET              /api/ops/healthcheck                             api_ops_healthcheck   [nc/routes/ops.py]
   506  GET              /api/ops/log-tail                                api_ops_log_tail   [nc/routes/ops.py]
    81  GET              /api/ops/logtail                                 api_ops_logtail   [nc/routes/ops.py]
   169  GET              /api/ops/metrics                                 api_ops_metrics   [nc/routes/ops.py]
   152  GET              /api/ops/resource_history                        api_ops_resource_history   [nc/routes/ops.py]
   392  GET              /api/ops/version                                 api_ops_version   [nc/routes/ops.py]
   238  GET              /api/outcomes                                    api_outcomes   [nc/routes/auskunft.py]
   327  POST             /api/overlay/config                              api_overlay_config   [nc/routes/overlay.py]
   294  POST             /api/overlay/event                               api_overlay_event   [nc/routes/overlay.py]
   172  GET              /api/overlay/state                               api_overlay_state   [nc/routes/overlay.py]
   269  GET              /api/profile/<username>                          api_profile   [nc/routes/beobachtung.py]
   591  POST             /api/profile/lookup-bulk                         api_profile_lookup_bulk   [nc/routes/beobachtung.py]
   566  GET              /api/profile/snapshots/<username>                api_profile_snapshots   [nc/routes/beobachtung.py]
   308  GET              /api/public/stats                                api_public_stats   [nc/routes/auskunft.py]
   144  GET              /api/pulse                                       api_pulse   [nc/routes/auskunft.py]
   998  GET              /api/rec/classify/<int:rec_id>                   api_rec_classify   [nc/routes/recordings.py]
  1193  GET              /api/rec/compress-candidates                     api_rec_compress_candidates   [nc/routes/recordings.py]
  1221  GET              /api/rec/orphans                                 api_rec_orphans   [nc/routes/recordings.py]
  1241  POST             /api/rec/orphans/clean                           api_rec_orphans_clean   [nc/routes/recordings.py]
   985  GET              /api/rec/quality/<int:rec_id>                    api_rec_quality   [nc/routes/recordings.py]
  1139  POST             /api/rec/retention/apply                         api_rec_retention_apply   [nc/routes/recordings.py]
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
  1384  GET              /api/recordings/session/<sid>                    api_recording_session   [nc/routes/recordings.py]
  1538  POST             /api/recordings/session/<sid>/join               api_recording_session_join   [nc/routes/recordings.py]
  1348  GET              /api/recordings/sessions                         api_recording_sessions   [nc/routes/recordings.py]
   866  GET              /api/recordings/starred                          api_recordings_starred   [nc/routes/recordings.py]
   755  GET              /api/recordings/trash                            api_trash_list   [nc/routes/recordings.py]
   517  POST             /api/restream/<int:rid>/delete                   api_restream_delete   [nc/routes/restream.py]
   495  POST             /api/restream/<int:rid>/edit                     api_restream_edit   [nc/routes/restream.py]
   561  POST             /api/restream/<int:rid>/start                    api_restream_start   [nc/routes/restream.py]
   578  POST             /api/restream/<int:rid>/stop                     api_restream_stop   [nc/routes/restream.py]
   630  GET              /api/restream/chatfeed                           api_restream_chatfeed   [nc/routes/restream.py]
   464  POST             /api/restream/create                             api_restream_create   [nc/routes/restream.py]
   279  GET              /api/restream/deck                               api_restream_deck   [nc/routes/restream.py]
   768  GET              /api/restream/figur                              api_restream_figur   [nc/routes/restream.py]
   774  POST             /api/restream/figur                              api_restream_figur_setzen   [nc/routes/restream.py]
   172  GET              /api/restream/health                             api_restream_health   [nc/routes/restream.py]
   652  POST             /api/restream/layout                             api_restream_layout   [nc/routes/restream.py]
   427  GET              /api/restream/list                               api_restream_list   [nc/routes/restream.py]
   698  GET              /api/restream/pausenbild                         api_restream_pausenbild   [nc/routes/restream.py]
   718  POST             /api/restream/pausenbild                         api_restream_pausenbild_hochladen   [nc/routes/restream.py]
   744  DELETE           /api/restream/pausenbild                         api_restream_pausenbild_zuruecksetzen   [nc/routes/restream.py]
   705  GET              /api/restream/pausenbild/bild                    api_restream_pausenbild_bild   [nc/routes/restream.py]
   140  POST             /api/restream/report                             api_restream_report   [nc/routes/restream.py]
   591  POST             /api/restream/start_all                          api_restream_start_all   [nc/routes/restream.py]
   617  POST             /api/restream/stop_all                           api_restream_stop_all   [nc/routes/restream.py]
   205  GET              /api/restream/testpush                           api_testpush_status   [nc/routes/restream.py]
   230  POST             /api/restream/testpush                           api_testpush_run   [nc/routes/restream.py]
   402  GET              /api/restream/verify                             api_restream_verify   [nc/routes/restream.py]
   166  GET              /api/retention/preview                           api_retention_preview   [nc/routes/wartung.py]
   180  POST             /api/retention/run                               api_retention_run   [nc/routes/wartung.py]
   619  POST             /api/schedule/add                                api_schedule_add   [nc/routes/settings.py]
   609  GET              /api/schedule/list                               api_schedule_list   [nc/routes/settings.py]
   649  POST             /api/schedule/remove                             api_schedule_remove   [nc/routes/settings.py]
    66  POST             /api/scheduler/add                               api_scheduler_add   [nc/routes/scheduler.py]
    87  POST             /api/scheduler/delete                            api_scheduler_delete   [nc/routes/scheduler.py]
    53  GET              /api/scheduler/list                              api_scheduler_list   [nc/routes/scheduler.py]
   103  POST             /api/scheduler/toggle                            api_scheduler_toggle   [nc/routes/scheduler.py]
   366  GET              /api/search                                      api_search   [nc/routes/auskunft.py]
    94  GET              /api/selftest                                    api_selftest   [nc/routes/selbsttest.py]
   456  GET              /api/shield/stats                                api_shield_stats   [nc/routes/auskunft.py]
   128  GET              /api/stats                                       api_stats   [nc/routes/stats.py]
   219  GET              /api/stats/failures-by-pattern                   api_failures_by_pattern   [nc/routes/stats.py]
   214  GET              /api/stats/tiktok-status                         api_tiktok_status   [nc/routes/stats.py]
   274  GET              /api/stats/timeline                              api_stats_timeline   [nc/routes/stats.py]
   113  GET              /api/storage                                     api_storage   [nc/routes/wartung.py]
   119  POST             /api/storage/cleanup                             api_storage_cleanup   [nc/routes/wartung.py]
   579  GET              /api/stream/inspect/<username>                   api_stream_inspect   [nc/routes/beobachtung.py]
   398  GET              /api/stream/timeline                             api_stream_timeline   [nc/routes/beobachtung.py]
   428  GET              /api/stream/transcript                           api_stream_transcript   [nc/routes/beobachtung.py]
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
    75  GET              /api/system                                      api_system   [nc/routes/systemlage.py]
   116  GET              /api/system-resources                            api_system_resources   [nc/routes/health.py]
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
   122  POST             /api/tunnel/set                                  api_tunnel_set   [nc/routes/ops.py]
   101  GET              /api/tunnel/status                               api_tunnel_status   [nc/routes/ops.py]
   133  POST             /api/tunnel/test                                 api_tunnel_test   [nc/routes/ops.py]
   114  POST             /api/tunnel/toggle                               api_tunnel_toggle   [nc/routes/ops.py]
   125  GET              /api/twitch/oauth/callback                       api_twitch_oauth_callback   [nc/routes/twitch.py]
    77  POST             /api/twitch/oauth/redirect                       api_twitch_oauth_redirect   [nc/routes/twitch.py]
   101  GET              /api/twitch/oauth/start                          api_twitch_oauth_start   [nc/routes/twitch.py]
    55  GET              /api/twitch/oauth/status                         api_twitch_oauth_status   [nc/routes/twitch.py]
   454  GET              /api/update/backups                              api_update_backups   [nc/routes/ops.py]
   420  GET              /api/update/check                                api_update_check   [nc/routes/ops.py]
   479  POST             /api/update/restart                              api_update_restart   [nc/routes/ops.py]
   459  POST             /api/update/rollback                             api_update_rollback   [nc/routes/ops.py]
   442  POST             /api/update/start                                api_update_start   [nc/routes/ops.py]
   435  GET              /api/update/status                               api_update_status   [nc/routes/ops.py]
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
   470  GET              /metrics                                         api_prometheus_metrics   [nc/routes/beobachtung.py]
   134  GET              /overlay/chat                                    overlay_chatbild   [nc/routes/overlay.py]
   149  GET              /overlay/chat.json                               overlay_chatbild_daten   [nc/routes/overlay.py]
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

## Top-Level-Symbole in bot.py (625 Funktionen, 4 Klassen)

```
 27920-27942  _abbruch_datenbank_unlesbar
  2976-2977   _abo_key
  2997-3015   _abo_probe_dump
 28044-28060  _abschied_wachen
 28063-28081  _abschluss
 17717-17724  _ad_allowlist
 18880-18886  _agent_for
 18889-18905  _ai_telemetry
 19548-19566  _alert
 23201-23251  _alert_monitor_loop
 20285-20342  _alte_beilagen_einsammeln
 23638-23700  _announce_loop
  3928-3938   _anthropic_key
  3941-3943   _anthropic_model
 10995-10998  _arg_int
  2968-2973   _as_dict
 27606-27615  _async_exc_handler
 19769-19791  _audio_tap_cmd
 20854-20913  _audio_tap_melden
 19805-19829  _audio_tap_sammler
 23973-24022  _aufnahme_an_server
 10333-10370  _aufnahme_beim_stopp_sichern
 20227-20248  _aufnahme_chat_ausklang
 20211-20224  _aufnahme_chat_beginnen
 20370-20391  _aufnahme_chat_dienst
 20595-20667  _aufnahme_chat_einarbeiten
 20206-20208  _aufnahme_chat_modus
 20394-20443  _aufnahme_chat_nachtrag
 20251-20282  _aufnahme_chat_vormerken
 20361-20367  _aufnahme_chat_wecken
 26722-26724  _aufnahme_deckel
 20446-20472  _aufnahme_fertigmachen
 23887-23956  _aufnahme_nach_discord
 10373-10391  _aufnahme_platz_frei
 10258-10303  _aufnahme_verteilen
 28008-28028  _aufnahmen_abschliessen
 27945-28005  _aufraeumen
 24904-24913  _auszeit_gescheitert
 11284-11353  _auth_cookie
 11238-11280  _auth_guard
  2196-2201   _auto_on
 21569-21595  _auto_restream_loop
 14993-15026  _avatar_figur_anwenden
 14628-14641  _avatar_figur_melden
 14955-14990  _avatar_figur_tauschen
 14583-14625  _avatar_frames_laden
 14644-14682  _avatar_mund_laden
 14685-14701  _avatar_mundlage
  1311-1328   _avatar_pfade
 14704-14718  _avatar_satz_fehlt
 14721-14781  _avatar_satz_laden
 24887-24890  _azrael_angesprochen
 17767-17780  _azrael_brain_kontext
 25026-25046  _azrael_broadcast_reply
 24838-24869  _azrael_chat_reply
 24810-24835  _azrael_chat_should_reply
 24954-24956  _azrael_gate_cfg
  4474-4490   _azrael_ki
 18908-18922  _azrael_live_state
  4493-4516   _azrael_lokal
 24893-24898  _azrael_nur_lesend
 22647-22661  _azrael_overlay_state
 18964-18972  _azrael_persona_kern
 19427-19484  _azrael_proactive_loop
 24872-24884  _azrael_quote
 18728-18784  _azrael_reaction_to_chats
 24959-24966  _azrael_reply_all_chats
  4519-4534   _azrael_schweigt_melden
 24797-24807  _azrael_self_names
 24994-25023  _azrael_send_to
 14544-14580  _azrael_spricht
 15155-15168  _azrael_stimme_stumm
 18928-18961  _azrael_system
 23335-23338  _backup_active
 23416-23429  _backup_loop
  5733-5756   _betreiber_pruefen
 26811-26815  _betrieb
 27679-27688  _brain_crowdsec_snap
 27847-27850  _brain_db_health
 26009-26049  _brain_fragen
 23122-23131  _brain_growth_loop
 11693-11720  _brain_growth_snapshot
  2887-2921   _brain_hint_delay
 27751-27786  _brain_moderation_snap
  7053-7081   _brain_notify
 27853-27875  _brain_recording_snap
 27691-27748  _brain_restream_health
 27878-27891  _brain_tiktok_status_snap
 12534-12555  _browser_push
 15236-15240  _build_restream_cmd
  5759-5786   _can_stop_tracking
  2307-2329   _capture_set_cookies
 13166-13169  _cfg_get
 13172-13174  _cfg_set
 22310-22349  _channel_set_all
 13609-13612  _chat_connected
 13615-13631  _chat_disconnected
 20355-20358  _chat_einarbeiten_async
 19158-19178  _chat_hype
  9749-9779   _chat_is_forum
 24916-24948  _chat_ki_einstufen
 20175-20200  _chat_listener_abbauen
 19181-19193  _chat_meme_pruefen
  9921-9956   _chat_migriert
  9959-9960   _chat_migriert_async
 13645-13647  _chat_sanitize
 13594-13606  _chat_stat
  4346-4358   _check_ai_models_sync
 11888-11931  _classify_pool_anonymity
   935-957    _claude_chat_sync_metered
 11040-11046  _client_ip
 24439-24453  _clip_chat_ass
 23784-23830  _clip_prune
 23833-23843  _clip_recfile_for
 24350-24427  _clip_schneiden
 24456-24462  _clip_should_velocity
 24025-24111  _clip_to_discord
 20556-20561  _clips_abwarten
  4128-4137   _close_ai_session
 25077-25092  _cohost_broadcast
 25062-25063  _cohost_cfg
 25119-25131  _cohost_fire_highlight
 25066-25074  _cohost_gate
 25095-25116  _cohost_highlight
  7431-7492   _cookie_alarm_loop
  2397-2398   _cookie_autofetch_info
  2381-2385   _cookie_autorefresh_info
 27276-27298  _cookie_bezug_loop
 27301-27326  _cookie_bezug_runde
  2284-2288   _cookie_header
 11049-11054  _cookie_sicher
  2410-2424   _cookies_selbst_holen
  4624-4626   _create_index_safe
  7317-7344   _daily_summary_loop
  3454-3479   _darf_ytdlp_nachschlagen
 12702-12723  _dashboard_adresse
 11069-11073  _dashboard_hostnamen
  1593-1623   _dashboard_trackings_umziehen
 24430-24436  _datei_weg
 23175-23198  _db_maintenance_loop
  7267-7314   _db_vacuum_loop
 12726-12735  _deck_intern_url
 17740-17764  _detect_foreign_ad
  1874-1885   _diag_path_owner
 19248-19293  _director_finalize
 20844-20851  _director_for
 19197-19245  _director_mark
 24263-24266  _disc_state_get
 24269-24276  _disc_state_set
 23959-23970  _discord_aufnahme_gilden
 23103-23112  _discord_bot_starten
 23066-23077  _discord_einladung_merken
 23115-23119  _discord_invite
 23080-23100  _discord_kontext
 24224-24260  _discord_live_thread
 19487-19499  _discord_notify
 23038-23063  _discord_ops_alert
 24122-24220  _discord_post_user
 23703-23709  _discord_stop
  7347-7428   _disk_alarm_loop
 27147-27198  _disk_autoclean
 27462-27475  _disk_guard_loop
 14523-14530  _drossel_hoeher
 14519-14520  _drossel_stufe
 14533-14541  _drossel_zuruecksetzen
 12904-12906  _dump_all_threads
 26818-26832  _einstellungen_startzeile
  2456-2537   _ensure_cookie_file_netscape
  9850-9853   _ensure_notify_topic
 12038-12075  _ensure_proxy_ready
  9789-9812   _ensure_topic
   778-780    _env_int
   783-785    _env_int_range
 19532-19545  _event_webhook
 13392-13405  _evolution_loop
  6459-6493   _extract_file_payload
  1575-1590   _fanout_ziele
 28084-28149  _fatal_vom_botteil
 26727-26742  _fd_grenze_anheben
  5301-5311   _fehler_text
 10986-10992  _feld_falsch_handler
 11787-11805  _fetch_proxy_list
 20144-20172  _fetch_tiktok_room_id
   863-866    _ff_cmd
 20569-20592  _ffprobe_masse
 14447-14463  _fifo_schreiber_wecken
 14235-14240  _find_chromium
  3849-3851   _find_external_recorder
  2600-2602   _find_stream_urls
 13215-13240  _fire_webhooks
  8380-8390   _fork_safe
   968-981    _freeai_chat_sync_metered
  4116-4125   _get_ai_session
  8208-8248   _get_live_info
  3297-3304   _get_resolve_semaphore
  8921-9356   _handle_single_tracking
 26931-26933  _hb
 26936-26953  _hb_while
 21822-21833  _healthz_fuer_aufrufer
 26977-27005  _heap_zurueckgeben
 11357-11374  _herkunft_guard
 13659-13661  _highlight_cfg
 13664-13693  _highlight_observe
 12738-12748  _htmlov_basis_url
 14307-14315  _htmlov_bild_schreiben
 14276-14304  _htmlov_dauerbrowser
 14255-14273  _htmlov_screenshot_cmd
 14243-14252  _htmlov_url
 19831-19841  _httpx_proxy
 13248-13260  _in_quiet_hours
 27906-27917  _init_db_oder_abbruch
 28763-28794  _install_fast_eventloop
 10880-10934  _install_fast_json
 12909-12925  _install_faulthandler
 21615-21624  _intel_ensure_schema
 21667-21702  _intel_index_loop
 21636-21651  _intel_index_one
 21627-21633  _intel_semantic
  5711-5731   _is_authorized
  8747-8768   _is_dead
  2096-2103   _is_process_running
  7083-7090   _is_quiet_hours
  1464-1473   _is_upload_window
  5133-5148   _iso
 11057-11066  _ist_lokal
 10969-10982  _json_error_handler
  4190-4209   _ki_nach_deckwahl
  4267-4276   _ki_rueckfall_melden
  8622-8629   _kick_cluster_gefunden
  8557-8619   _kick_cluster_weiter
  7132-7174   _kick_follower_count
  7116-7119   _kick_slug
  8527-8554   _kick_ws_pause
 27894-27903  _kickmod_boot
 11423-11440  _koerper_guard
 22545-22556  _kokoro_melden
 22559-22573  _kokoro_sagen
 27242-27245  _lagebild_discord_aufnahme
 27255-27259  _lagebild_kick_chat
 27248-27252  _lagebild_overlay
 27262-27264  _lagebild_spendenziel
 27229-27239  _lagebild_upload
 13277-13279  _latest_popularity
  2030-2039   _laufstand
 27417-27459  _laufstand_loop
 26855-26893  _leistung_erheben
  8097-8124   _link_video_senden
  8908-8919   _live_check_frist_melden
  3031-3044   _live_ohne_stream
 21252-21301  _live_react_loop
 20916-21238  _live_react_worker
  3697-3811   _live_status_aufloesen
 18787-18798  _live_transcript_push
 21240-21250  _live_users
 19354-19424  _living_title_loop
 23341-23413  _local_backup_scan
  5067-5096   _lock_update
 10951-10965  _log_5xx
 26896-26928  _log_schleuse_pruefen
   853-860    _log_sicher
 15248-15260  _looks_like_codec_err
 15243-15245  _looks_like_source_expired
  8466-8475   _loop_erholt
  8432-8463   _loop_fehler
 12928-12937  _loop_heartbeat
 26633-26666  _loop_lag_monitor
 26680-26700  _loop_stockung_melden
 26703-26713  _loop_takt_starten
 12940-13013  _loop_watchdog_thread
 18664-18681  _loyalty_add
 18655-18661  _loyalty_get
 18684-18692  _loyalty_top
  5412-5431   _manual_status
  8770-8771   _mark_dead
 12258-12274  _marketing_loop
 24973-24991  _maybe_handle_command
 27561-27585  _maybe_hype_clip
 23753-23781  _meme_klassifizieren
 20475-20477  _meme_reel_an
 20480-20553  _meme_zusammenschnitt
  4611-4616   _migrate_columns
 25261-25272  _mod_is_exempt
 25275-25280  _mod_warn_first
 25283-25286  _mod_warn_text
 13434-13453  _modlog
 13417-13431  _modlog_schreiben
  1119-1121   _multistream_targets
  3482-3518   _nachschlag_ytdlp
  8393-8394   _nc_create_subprocess_exec
  8397-8398   _nc_create_subprocess_shell
 12372-12389  _news_loop
 13476-13478  _normalize_ingest
  2818-2835   _note_check_duration
  9844-9847   _notify_topic_name
  4212-4217   _nur_free
  4220-4224   _nur_free_sync
  4227-4264   _nur_lokal_sync
  3022-3028   _offline_ergebnis
  3521-3544   _ohne_url_melden
 18813-18821  _oracle_memories
 19108-19142  _oracle_memorize
 18824-18837  _oracle_persona
 18806-18810  _oracle_recent_text
 13882-13883  _ov_atomic_write
 13873-13875  _ov_bar
 17645-17657  _ov_clip_text
 13878-13879  _ov_oneline
 13972-14033  _overlay_kanalweit
 22696-22754  _overlay_push
 14189-14232  _overlay_render_size
 14036-14063  _overlay_sendebild_schreiben
 13545-13549  _overlay_session_reset
 22663-22665  _overlay_src_ok
 13892-13904  _overlay_takt
 17727-17737  _own_invites
 19630-19645  _parakeet_melden
 14184-14186  _parse_size
 15220-15229  _pause_avatar_feeder
  7742-7775   _pause_resume_cmd
  2335-2379   _persist_refreshed_cookies
  2238-2270   _pick_checked_pull_proxy
 11123-11138  _pin_auth_value
 11227-11228  _pin_clear_fail
 11191-11194  _pin_global_gesperrt
 11144-11155  _pin_hmac_schluessel
 11197-11204  _pin_locked
 11207-11224  _pin_note_fail
 11158-11179  _pin_ok
 22447-22472  _piper_pick_model
 22576-22641  _piper_say
 13177-13212  _post_json_threaded
 14163-14181  _probe_video_size
  2124-2141   _proc_is_recorder
 12007-12035  _proxy_pool_refresh_loop
  2204-2235   _proxy_report_recording
  9495-9579   _pruef_runde
  9454-9492   _pruefstand_melden
 26762-26773  _pruefung_verworfen
 12894-12896  _prune_stall_dumps
  2401-2407   _pull_proxy_still
 19503-19529  _push_notify
 11443-11445  _pwa_dir
 11856-11873  _quick_validate_proxy
 13243-13245  _quiet_hours_config
 11386-11419  _rate_guard
  3047-3075   _raumsperre_fragen
 18625-18631  _react_warn
  8295-8334   _reap_proc
 11076-11092  _rebinding_melden
 10188-10255  _rec_auto_abschalten
 10135-10185  _rec_frueh_getrennt
 10000-10080  _rec_kategorie_melden
 10083-10132  _rec_totstreak_fortschreiben
  2858-2880   _record_check_outcome
   848-850    _redact_stream_urls
 11934-12004  _refresh_proxy_pool
  2635-2726   _resolve_via_html
  3078-3274   _resolve_via_webcast_api_v2
  3342-3430   _resolve_via_ytdlp
 24496-24625  _resolve_youtube_ingest
  2611-2632   _resolver_stumm
 13528-13539  _restream_active_sources
 14784-14939  _restream_avatar_feeder_start
 14942-14952  _restream_avatar_feeder_stop
 20670-20808  _restream_chat_guardian
 13696-13781  _restream_chat_push
 13858-13868  _restream_chat_push_async
 14466-14483  _restream_chatbild_start
 27789-27844  _restream_durchreicher
 15202-15217  _restream_fueller_cmd
 14318-14444  _restream_html_overlay_start
 14486-14506  _restream_html_overlay_stop
 21553-21566  _restream_liste_abgleichen
 13487-13510  _restream_overlay_files
 21304-21336  _restream_platform_state
 21512-21547  _restream_resume_after_restart
 13812-13829  _restream_soll_schreiben
 13832-13855  _restream_status_schreiben
 15078-15152  _restream_tts_enqueue_wav
 14109-14157  _restream_tts_feeder
 14106-14107  _restream_tts_fifo_path
 15029-15060  _restream_tts_start
 15062-15076  _restream_tts_stop
 21342-21509  _restream_verify_loop
 23306-23318  _retention_loop
 23300-23303  _retention_scan
  2979-2981   _room_is_abo
  6496-6651   _run_ai_call
 13036-13049  _run_async_from_flask
 28752-28760  _run_selfcheck_and_exit
 23321-23332  _s3_client
  8797-8867   _safe_send
  5375-5391   _sample_net_throughput
 28732-28749  _sc_bericht
 28673-28729  _sc_dienste
 28580-28670  _sc_ki_und_stimme
 28531-28577  _sc_umgebung
  2924-2954   _schedule_next_check
 23254-23297  _scheduler_loop
  4619-4621   _schema_pk
 13052-13057  _scraper_session
 25289-25328  _screen_full
 12434-12471  _sec_headers
  2595-2597   _select_stream_from_data_section
 28441-28528  _selfcheck
  9856-9890   _send_live_notice
  1487-1491   _should_defer_upload
 23846-23884  _shrink_for_discord
 11448-11481  _sicheres_ziel
 23134-23172  _sicherheits_erinnerung_loop
 27482-27499  _sign_health_check
 27502-27521  _sign_health_loop
  5151-5181   _sitzung_bestimmen
 21802-21815  _sparen_lage
  8410-8421   _spawn
 29185-29215  _spawn_from_flask
 26776-26782  _speicher_maps
 26785-26800  _speicher_pflegen
 19843-20141  _start_chat_listener
 26745-26759  _start_gesperrt
 13016-13033  _start_loop_watchdog
 12320-12369  _stats_loop
 12299-12302  _stats_output_path
 12305-12317  _stats_write
 22532-22542  _stimme_laenge
 22484-22498  _stimme_saubern
 22505-22529  _stimme_schon_gesagt
  9435-9451   _storage_cleanup_loop
 27541-27548  _story_for
  3873-3879   _stream_url_expiry
  3881-3886   _stream_url_ttl
 17690-17697  _streamer_persona_get
 23438-23596  _system_backup
 23605-23635  _system_backup_loop
 12854-12872  _task_auf_bot_schleife
 26286-26302  _telegram_befehlsmenue
  8478-8524   _telegram_polling_fehler
 26318-26353  _telegram_starten
  1545-1572   _telegram_ziele
 11808-11847  _test_proxy
 12230-12246  _testpush_resolve_live
 20564-20566  _text_schreiben
  8064-8072   _tg_botname
  8022-8061   _tg_ki_dialog
  9908-9918   _tg_migriert_laden
  9904-9905   _tg_migriert_pfad
  8773-8794   _tg_sprache_setzen
  9718-9728   _tg_topics_load_into_mem
  9715-9716   _tg_topics_path
  9730-9737   _tg_topics_save
 19299-19327  _titel_setzen
 19330-19351  _titel_verteilen
 11095-11105  _token_ok
  9815-9831   _topic_anlegen
  9740-9747   _topic_forget
 13263-13274  _tracking_max_duration
  4881-4895   _tracking_remove_cleanup
  4912-4924   _tracking_resume_cleanup
  1932-1955   _try_attach_file_handler
 22474-22482  _tts_cleanup
 27201-27221  _tunnel_lage
 27362-27414  _tunnel_wacht_loop
 21973-22026  _twitch_channel_status
 25331-25492  _twitch_chat_loop
 24282-24295  _twitch_clip_versuchen
 25142-25248  _twitch_eventsub_loop
  1676-1696   _upload_queue_abarbeiten
  1523-1543   _upload_queue_add
  1641-1649   _upload_queue_count
  1699-1743   _upload_queue_eintrag
  1493-1497   _upload_queue_load
  1746-1779   _upload_queue_nachher
  1483-1485   _upload_queue_path
  1626-1630   _upload_queue_remove
  1517-1521   _upload_queue_save
  1500-1515   _upload_queue_schreibbar
  1633-1639   _upload_queue_update
 10306-10330  _upload_rest_sichern
  1651-1673   _upload_window_loop
  8268-8275   _uptime_s
 13464-13473  _url_host
  3547-3645   _url_nachschlag
   928-932    _usage_record_claude
 27654-27676  _v37_pause_source
 27618-27628  _v37_restream_restart
 27631-27651  _v37_unpause_source
  8696-8740   _verbindung_verloren
  7212-7256   _viewer_sample_loop
 11231-11234  _wants_html
  8278-8292   _warn_empty_env
 27008-27133  _watchdog_loop
 24769-24777  _wchat_thank_ok
 27329-27359  _werkzeug_wacht_loop
 19571-19609  _whisper_get_model
  8369-8377   _whisper_native_section
 18612-18618  _whisper_pool
 19735-19767  _whisper_segments
 19611-19627  _whisper_stumm
 19648-19732  _whisper_transcribe
 13945-13969  _write_restream_overlay
 13907-13942  _write_restream_overlay_async
 25668-25713  _youtube_api_chat_loop
 22029-22132  _youtube_api_status
 22135-22202  _youtube_channel_status
 25716-25889  _youtube_chat_loop
 24298-24323  _youtube_clip_versuchen
 24631-24644  _youtube_restream_autoconfig
 24647-24671  _youtube_restream_autoconfig_inner
 24738-24766  _youtube_send
 22266-22307  _youtube_set_channel
 24674-24708  _yt_access_token
 25539-25598  _yt_api_nachricht
 25518-25536  _yt_bezahlt
 25604-25665  _yt_chat_lesen
 24711-24726  _yt_live_chat_id
 24734-24735  _yt_sendrate_cfg
 25495-25515  _yt_timeout
  3321-3322   _ytdlp_detect_available
  3337-3339   _ytdlp_einzeln
  3324-3335   _ytdlp_note_result
 12899-12901  _zombie_child_count
  7177-7209   _zuschauer_holen
 26835-26852  _zustand_kennzahlen
  8144-8168   about
  4800-4804   add_ai_log_entry
  5189-5283   add_recording
  4856-4873   add_tracking
  6654-6687   ai
  4367-4466   ai_chat
  4566-4576   ai_history_append
  4578-4583   ai_history_clear
  4555-4564   ai_history_load
  4540-4553   ai_rate_limit_check
  6716-6724   aireset
 18975-18994  azrael_chat
 25894-25997  brain_cmd
  3889-3894   build_recording_cmd
  4876-4879   bulk_add_trackings
  7495-7554   bulkadd
  9582-9698   check_all_trackings
  4927-4939   claim_live_transition
 17783-18544  class KickModerator
 15263-17533  class RestreamManager
  5099-5100   class _AufnahmeLockVerloren
  8632-8693   class _KickClusterSuche
 12118-12160  classify_proxy_anonymity
  6762-6959   cleanup
  5652-5658   cleanup_old_recordings
  5124-5131   clear_recording
 24326-24347  clip_moment
  7617-7693   cookies_cmd
  7696-7739   cookies_datei_cmd
  4847-4853   count_trackings_for_chat
  4787-4798   decide_preferred_recorder
  6154-6301   diag
 26168-26229  einnahmen_cmd
  4748-4764   finish_recording_attempt
  4900-4902   get_all_active_trackings
  5285-5288   get_all_recordings
  4726-4729   get_archive_entry
  2441-2446   get_cookie_health
  5355-5361   get_event_log
  4771-4785   get_last_recording_attempt
  3648-3690   get_live_status
  5366-5369   get_priority_poll_interval
  4766-4769   get_recent_recording_attempts
  5290-5293   get_recording_by_id
  4056-4085   get_redis
  5646-5650   get_storage_stats
  5405-5407   get_tiktok_status_distribution
  4941-4950   get_tracking_state
  4897-4898   get_trackings_for_group
 10394-10862  handle_recording_finished
 26278-26283  hilfe_cmd
  4634-4699   init_db
  5928-5966   live
  8870-8900   live_check_worker
  4140-4187   llm_chat
  4297-4338   llm_chat_sync
  4282-4294   llm_list_models
  5314-5347   log_event
  2058-2091   log_recording_failure
  7889-7938   logs_cmd
 28152-28431  main
  6690-6713   on_ai_media
  8015-8019   on_ai_reply
  8127-8141   on_azrael_mention
  8173-8203   on_callback
  9963-9981   on_chat_migration
  8081-8094   on_link_video
 19000-19105  oracle_handle
  7778-7781   pause_tracking
  5701-5706   profile_keyboard
  5881-5925   quelle
  7840-7886   quota
  9358-9432   reaper_loop
  5401-5403   record_tiktok_status
  6729-6759   recstatus
  4087-4095   redis_get_json
  4098-4104   redis_set_json
 26305-26315  report_cmd
 12163-12165  report_proxy_result
  2729-2771   resolve_tiktok_live_stream
  7784-7787   resume_tracking
 26356-26613  run_bot
 12751-12845  run_flask
  4807-4813   save_tiktok_check
  5103-5122   set_recording_file
  4905-4909   set_tracking_paused
 26263-26275  spenden_cmd
  9987-9998   split_and_send_video
  5791-5833   start
  4732-4746   start_recording_attempt
  6962-7000   stats
  5570-5623   stop_manual_recording
  7790-7837   stoprec
  7101-7109   summary_cmd
  7941-8012   sysres
  6303-6447   teststream
  5835-5876   tiktok
  7557-7614   topusers
  6003-6060   track
  5968-6000   track_exact
  6085-6152   tracklist
  5434-5568   trigger_manual_recording
  5029-5064   try_acquire_recording_lock
 26232-26260  unpause_cmd
  6062-6083   untrack
 26052-26165  update_cmd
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
koerper.py             antwort, art_von, class FeldFalsch, ganzzahl, kein_objekt, text, textliste, zahl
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
news.py                absaetze, aktive_agenten, azrael_creator_take, build_items, class NewsConfig, class NewsState, collect_facts, config, configure, creator_activity, creator_dossier_generate, creator_facts_line, enabled, generate, item_id, merge, output_path, phrase, phrase_impl, read_items, render_json, should_generate, state, state_save, write_items
notes.py               add_annotation, delete_annotation, set_recording_note, set_tracking_notes, toggle_bookmark
oauthpage.py           kick, twitch
oauthredirect.py       configure, public_base_url, redirect_env, redirect_public, redirect_source, redirect_uri
oeffentlichestats.py   configure, public_stats
outcomes.py            get_outcome_breakdown
overlaybrowser.py      browser_cmd, class Dauerbrowser, class OverlayBrowserFehler, class SeiteNichtErreichbar, fifo_schreiben, gruppe_befund, lage, png_vollstaendig, teilen
overlaytext.py         alert_fuer, configure, follow_zeile, gehoert_zu, latest_popularity, ov_atomic_write, ov_bar, ov_oneline, overlay_src_ok, overlay_url, quelle_zeile, reaktion_fuer, ziele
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
sendelage.py           bauen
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
test_m6.py             class LlamaCppMock, main
test_m7.py             db_conn, main
```
