"""A tab page that scrolls instead of being squeezed (docs/DESKTOP_PHONE_PREVIEW_PLAN.md P6).

On a phone-sized preview the room, sprite, background and font editors (and the Welcome tab) need
more room than the window has, and Qt then squeezes their fields below their own minimum size, so
they overlap or are cut off. `set_scrolled(page, True)` moves the page's layout, with its widgets,
into a scroll area inside the same page, as the web editor's page scrolls on a phone. The page
itself stays where it is (in its tab), so nothing that finds an editor through the tabs changes.
`set_scrolled(page, False)` puts the layout back.
"""

from PySide6.QtWidgets import QFrame, QScrollArea, QVBoxLayout, QWidget


def is_scrolled(page) -> bool:
    return getattr(page, "_preview_scroll", None) is not None


def set_scrolled(page, on: bool):
    on = bool(on)
    if page is None or on == is_scrolled(page):
        return
    if on:
        layout = page.layout()
        if layout is None:
            return
        body = QWidget()
        body.setObjectName("PreviewScrollBody")
        body.setLayout(layout)                  # takes the layout, and its widgets, from the page
        area = QScrollArea()
        area.setObjectName("PreviewScroll")
        area.setFrameShape(QFrame.Shape.NoFrame)
        area.setWidgetResizable(True)           # the body fills the page when it fits
        area.setWidget(body)
        wrapper = QVBoxLayout(page)
        wrapper.setContentsMargins(0, 0, 0, 0)
        wrapper.addWidget(area)
        page._preview_scroll = (body, area, wrapper)
    else:
        body, area, wrapper = page._preview_scroll
        page._preview_scroll = None
        holder = QWidget()
        holder.setLayout(wrapper)               # takes the wrapper (and the scroll area) off the page
        page.setLayout(body.layout())           # the page's own layout and widgets come back
        holder.deleteLater()
