name = sale_names[key]
            shown = name if len(name) <= name_width else name[:name_width - 3] + "..."
            rows.append(
                f"{shown:<{name_width}}  {sale_counts[key]:>{count_width}}  "
                f"{format_pesos(sale_totals[key]):>{sold_width}}  "
                f"{format_pesos(sale_totals[key] * 30 // 100):>{pay_width}}"
            )
        total_sold = sum(sale_totals.values())
        total_sales = sum(sale_counts.values())
        rows.append("-" * len(header))
        rows.append(
            f"{'TOTAL':<{name_width}}  {total_sales:>{count_width}}  "
            f"{format_pesos(total_sold):>{sold_width}}  "
            f"{format_pesos(total_sold * 30 // 100):>{pay_width}}"
        )
        embeds = make_embed(
            f"🛒 Ventas · {date_range}", header, rows,
            f"{LOCAL_TZ.key} · Comisión calculada al 30% del total pagado",
            discord.Color.from_rgb(46, 204, 113),
        )
        for embed in embeds:
            await interaction.followup.send(embed=embed, ephemeral=True)
    else:
        await interaction.followup.send(
            f"🛒 **Ventas:** no encontré registros entre {date_range}. "
            f"Revisé {sale_messages} mensajes.", ephemeral=True
        )

    if worked_seconds or pending_counts:
        keys = sorted(
            set(worked_seconds) | set(pending_counts),
            key=lambda key: (-worked_seconds[key], hour_names[key].casefold()),
        )
        name_width = min(max(len("Trabajador"), *(len(hour_names[k]) for k in keys)), 26)
        shifts_width = max(len("Turnos"), *(len(str(shift_counts[k])) for k in keys))
        hours_width = max(len("Horas"), *(len(duration_text(worked_seconds[k])) for k in keys))
        pay_width = max(len("Pago"), *(len(format_pesos(wage_for(worked_seconds[k]))) for k in keys))
        pending_width = max(len("Pend."), *(len(str(pending_counts[k])) for k in keys))
        header = (
            f"{'Trabajador':<{name_width}}  {'Turnos':>{shifts_width}}  "
            f"{'Horas':>{hours_width}}  {'Pago':>{pay_width}}  {'Pend.':>{pending_width}}"
        )
        rows = []
        for key in keys:
            name = hour_names[key]
            shown = name if len(name) <= name_width else name[:name_width - 3] + "..."
            rows.append(
                f"{shown:<{name_width}}  {shift_counts[key]:>{shifts_width}}  "
                f"{duration_text(worked_seconds[key]):>{hours_width}}  "
                f"{format_pesos(wage_for(worked_seconds[key])):>{pay_width}}  "
                f"{pending_counts[key]:>{pending_width}}"
            )
        total_seconds = sum(worked_seconds.values())
        total_shifts = sum(shift_counts.values())
        total_pending = sum(pending_counts.values())
        rows.append("-" * len(header))
        rows.append(
            f"{'TOTAL':<{name_width}}  {total_shifts:>{shifts_width}}  "
            f"{duration_text(total_seconds):>{hours_width}}  "
            f"{format_pesos(wage_for(total_seconds)):>{pay_width}}  "
            f"{total_pending:>{pending_width}}"
        )
        embeds = make_embed(
            f"⏱️ Horas trabajadas · {date_range}", header, rows,
            f"{LOCAL_TZ.key} · $15.000 por hora · Turnos pendientes no incluidos en el pago",
            discord.Color.from_rgb(52, 152, 219),
        )
        for embed in embeds:
            await interaction.followup.send(embed=embed, ephemeral=True)
    else:
        await interaction.followup.send(
            f"⏱️ **Horas:** no encontré turnos completos ni entradas pendientes entre {date_range}. "
            f"Revisé {hours_messages} mensajes.", ephemeral=True
        )

    if skipped_channels:
        await interaction.followup.send(
            f"⚠️ No pude leer {len(skipped_channels)} canal(es). Revisa que el bot tenga permisos para ver el canal y leer su historial.",
            ephemeral=True,
        )


@bot.event
async def on_ready() -> None:
    print(f"Conectado como {bot.user} (ID: {bot.user.id})")


token = os.getenv("DISCORD_BOT_TOKEN")
if not token:
    raise RuntimeError("Configura DISCORD_BOT_TOKEN en las variables de entorno.")
bot.run(token)
