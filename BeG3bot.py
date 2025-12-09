import discord
from discord.ext import commands
from discord.ui import Button, View

intents = discord.Intents.default()
intents.message_content = True
intents.members = True  # Needed to access guild members
bot = commands.Bot(command_prefix="!", intents=intents)

# --- In-memory availability ---
availability = {}

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
DAY_EMOJIS = {True: "🟩", False: "🟥"}

# --- Generate embed with server nicknames ---
async def generate_embed(guild):
    embed = discord.Embed(
        title="📅 Weekly Availability",
        description="Click the buttons below to toggle your availability for each day.",
        color=0x2ECC71
    )

    if not availability:
        embed.add_field(
            name="No data yet",
            value="People will appear here once they click a day button.",
            inline=False
        )
        return embed

    # Table header
    lines = ["User            Mon Tue Wed  Thu Fri Sat Sun"]
    lines.append("--------------------------------------------")

    for user_id, days in availability.items():
        member = guild.get_member(user_id)
        if member:
            name = member.display_name  # server nickname
        else:
            try:
                user_obj = await bot.fetch_user(user_id)
                name = user_obj.name
            except:
                name = str(user_id)

        padded_name = f"{name:<15}"  # pad to 15 characters
        row = "  ".join(DAY_EMOJIS[days[d]] for d in DAYS)
        lines.append(f"{padded_name} {row}")

    embed.add_field(name="Schedule", value=f"```\n{chr(10).join(lines)}\n```", inline=False)
    return embed

# --- Button view ---
class AvailabilityButtons(View):
    def __init__(self):
        super().__init__(timeout=None)
        for day in DAYS:
            self.add_item(Button(
                label=day,
                style=discord.ButtonStyle.success,
                custom_id=f"day_{day}"
            ))

    async def interaction_check(self, interaction):
        custom_id = interaction.data["custom_id"]
        if not custom_id.startswith("day_"):
            return False

        day = custom_id.replace("day_", "")
        user_id = interaction.user.id

        if user_id not in availability:
            availability[user_id] = {d: False for d in DAYS}

        # Toggle availability
        availability[user_id][day] = not availability[user_id][day]

        # Update the embed
        await interaction.response.edit_message(embed=await generate_embed(interaction.guild), view=self)
        return True

# --- Command to post the schedule ---
@bot.command()
async def bgwhen(ctx):
    await ctx.send(embed=await generate_embed(ctx.guild), view=AvailabilityButtons())

# --- RUN BOT ---
bot.run("MTQ0ODAxOTE5ODI2MDI4NTQ4Mw.GPKiOq.qaDSW-SMCIN4T5JS8GG4sGF3nwjKGUxSvtG67k")