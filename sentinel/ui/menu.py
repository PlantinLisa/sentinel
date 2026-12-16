"""Interactive main menu for Sentinel."""

from prompt_toolkit import Application
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.layout import Layout, Window
from prompt_toolkit.layout.controls import FormattedTextControl
from prompt_toolkit.formatted_text import FormattedText
from prompt_toolkit.output import create_output
from prompt_toolkit.styles import Style


# ========================================
# MENU CONSTANTS
# ========================================

MENU_OPTIONS = [
    ("01", "System Overview"),
    ("02", "File Integrity Monitor"),
    ("03", "Security Log Analyzer"),
    ("04", "Security Audit"),
    ("05", "Security Reports"),
    ("06", "Settings"),
    ("00", "Exit"),
]


# ========================================
# MENU STYLES
# ========================================

MENU_STYLE = Style.from_dict(
    {
        "border": "ansicyan",
        "title": "bold ansicyan",
        "selected": "bold ansicyan",
        "normal": "ansiwhite",
        "number": "ansibrightblack",
        "exit": "ansired",
        "exit-selected": "bold ansired",
        "help": "ansibrightblack",
    }
)


# ========================================
# INTERACTIVE MENU
# ========================================


def display_menu() -> str:
    """Display the interactive menu and return the selected option."""

    selected_index = 0

    # Initialize keyboard bindings
    bindings = KeyBindings()

    # Get terminal output for dynamic sizing
    output = create_output()

    # ========================================
    # KEYBOARD NAVIGATION
    # ========================================

    @bindings.add("up")
    @bindings.add("k")
    def move_up(event) -> None:
        """Move the selection upwards."""

        nonlocal selected_index

        selected_index = (selected_index - 1) % len(MENU_OPTIONS)

    @bindings.add("down")
    @bindings.add("j")
    def move_down(event) -> None:
        """Move the selection downwards."""

        nonlocal selected_index

        selected_index = (selected_index + 1) % len(MENU_OPTIONS)

    @bindings.add("enter")
    def select_option(event) -> None:
        """Return the currently selected menu option."""

        event.app.exit(result=MENU_OPTIONS[selected_index][0])

    @bindings.add("q")
    @bindings.add("escape")
    @bindings.add("c-c")
    def exit_menu(event) -> None:
        """Exit the application safely."""

        event.app.exit(result="00")

    # ========================================
    # NUMBER SHORTCUTS
    # ========================================

    def register_shortcut(key: str, index: int) -> None:
        """Register a numeric keyboard shortcut."""

        @bindings.add(key)
        def select_by_number(event) -> None:
            """Select a menu option using its number."""

            nonlocal selected_index

            selected_index = index

    # Register shortcuts for keys 1 through 6 and 0
    for index, (number, _) in enumerate(MENU_OPTIONS):
        register_shortcut(str(int(number)), index)

    # ========================================
    # MENU RENDERING
    # ========================================

    def render_menu() -> FormattedText:
        """Build the formatted menu using the terminal width."""

        terminal_width = output.get_size().columns

        menu_width = 42
        padding = max(0, (terminal_width - menu_width) // 2)
        indent = " " * padding

        lines = FormattedText()

        # Create the top border
        title = " Main Menu "
        border = title.center(menu_width - 2, "─")

        lines.append(("class:border", f"{indent}╭{border}╮\n"))

        # Create an empty row
        empty_row = f"{indent}│{' ' * (menu_width - 2)}│\n"

        lines.append(("class:border", empty_row))

        # Render each menu option
        for index, (number, label) in enumerate(MENU_OPTIONS):
            is_selected = index == selected_index
            is_exit = number == "00"

            # Separate the exit option from the other options
            if is_exit:
                lines.append(("class:border", empty_row))

            # Determine the active selection indicator
            indicator = "❯" if is_selected else " "

            # Determine the text color
            if is_exit:
                style = "class:exit-selected" if is_selected else "class:exit"
            else:
                style = "class:selected" if is_selected else "class:normal"

            # Build the menu row
            content = f"  {indicator}  {number}   {label}"

            lines.append(("class:border", f"{indent}│"))

            lines.append((style, content.ljust(menu_width - 2)))

            lines.append(("class:border", "│\n"))

        lines.append(("class:border", empty_row))

        # Create the bottom border
        bottom_border = "─" * (menu_width - 2)

        lines.append(("class:border", f"{indent}╰{bottom_border}╯\n"))

        # Display keyboard instructions
        help_text = "↑ ↓ / j k Navigate   Enter Select"
        shortcut_text = "0-6 Shortcuts   Q Quit"

        lines.append(("class:help", "\n" + help_text.center(terminal_width)))

        lines.append(("class:help", "\n" + shortcut_text.center(terminal_width)))

        return lines

    # ========================================
    # APPLICATION INITIALIZATION
    # ========================================

    control = FormattedTextControl(
        text=render_menu,
        focusable=True,
        show_cursor=False,
    )

    window = Window(
        content=control,
        always_hide_cursor=True,
    )

    application: Application[str] = Application(
        layout=Layout(window),
        key_bindings=bindings,
        style=MENU_STYLE,
        full_screen=False,
        mouse_support=False,
        output=output,
        erase_when_done=True,
    )

    return application.run()
