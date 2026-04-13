from .i18n import set_locale


def main() -> None:
    set_locale()

    from .app import ElectionApp

    ElectionApp().run()


if __name__ == "__main__":
    main()
