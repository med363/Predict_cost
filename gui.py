"""Tkinter GUI wrapper for COD e-commerce profit calculator.

Tries to use customtkinter for a modern look, falls back to ttk if not available.
"""
from __future__ import annotations
import math
import sys
from typing import Dict

import tkinter as tk
from tkinter import ttk

try:
    import customtkinter as ctk
    USING_CT = True
except Exception:
    ctk = None
    USING_CT = False

try:
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    MATPLOTLIB = True
except Exception:
    MATPLOTLIB = False


class Calculator:
    """Standalone calculation logic (copied & simplified from streamlit app)."""
    def __init__(self):
        self.results = {}

    @staticmethod
    def _parse_percent(value: str | float) -> float:
        # Accept "40%", "40", 0.4
        if isinstance(value, (int, float)):
            v = float(value)
            if v > 1:
                return v / 100.0
            return v

        s = str(value).strip()
        if s.endswith('%'):
            try:
                return float(s.rstrip('%')) / 100.0
            except Exception:
                raise ValueError(f"Invalid percent: {value}")

        try:
            v = float(s)
            if v > 1:
                return v / 100.0
            return v
        except Exception:
            raise ValueError(f"Invalid percent: {value}")

    def calculate_profitability(self, inputs: Dict[str, float]) -> Dict[str, float]:
        delivery_rate = self._parse_percent(inputs.get('delivery_rate', 0.0))
        confirmation_rate = self._parse_percent(inputs.get('confirmation_rate', 0.0))

        total_leads = float(inputs.get('ad_loads', 0.0))
        cpl = float(inputs.get('cpl', 0.0))
        product_cost = float(inputs.get('product_cost', 0.0))
        selling_price = float(inputs.get('selling_price', 0.0))
        delivered_fee = float(inputs.get('delivered_fee', 0.0))
        return_fee = float(inputs.get('return_fee', 0.0))

        total_ad_cost = total_leads * cpl
        confirmed_orders = total_leads * confirmation_rate
        delivered_orders = confirmed_orders * delivery_rate
        returned_orders = max(0.0, confirmed_orders - delivered_orders)

        total_revenue = delivered_orders * selling_price
        total_product_cost = delivered_orders * product_cost
        total_delivery_fees = delivered_orders * delivered_fee
        total_return_fees = returned_orders * return_fee

        total_costs = (total_product_cost + total_ad_cost +
                       total_delivery_fees + total_return_fees)

        net_profit = total_revenue - total_costs
        profit_per_delivered = net_profit / delivered_orders if delivered_orders > 0 else 0.0
        profit_margin = (net_profit / total_revenue * 100.0) if total_revenue > 0 else 0.0

        self.results = {
            'total_leads': total_leads,
            'total_ad_cost': total_ad_cost,
            'confirmed_orders': confirmed_orders,
            'delivered_orders': delivered_orders,
            'returned_orders': returned_orders,
            'total_revenue': total_revenue,
            'total_costs': total_costs,
            'net_profit': net_profit,
            'profit_per_delivered': profit_per_delivered,
            'profit_margin': profit_margin,
            'total_product_cost': total_product_cost,
            'total_delivery_fees': total_delivery_fees,
            'total_return_fees': total_return_fees
        }
        # also include the parsed rates for UI meters
        self.results['delivery_rate'] = delivery_rate
        self.results['confirmation_rate'] = confirmation_rate
        return self.results


class App:
    def __init__(self, root=None):
        self.calculator = Calculator()

        if USING_CT:
            ctk.set_appearance_mode('dark')
            ctk.set_default_color_theme('blue')
            self.root = root or ctk.CTk()
            self.root.geometry('900x620')
            self.root.title('COD E-commerce Profitability — GUI')
            Frame = ctk.CTkFrame
            Label = ctk.CTkLabel
            Entry = ctk.CTkEntry
            Button = ctk.CTkButton
        else:
            self.root = root or tk.Tk()
            self.root.geometry('900x620')
            self.root.title('COD E-commerce Profitability — GUI (ttk)')
            Frame = ttk.Frame
            Label = ttk.Label
            Entry = ttk.Entry
            Button = ttk.Button

        # Main layout frames
        self.left = Frame(self.root)
        self.right = Frame(self.root)

        # Use grid for responsive layout
        # configure root grid to be responsive
        try:
            self.root.grid_columnconfigure(0, weight=46)
            self.root.grid_columnconfigure(1, weight=48)
            self.root.grid_rowconfigure(0, weight=1)
        except Exception:
            pass

        self.left.grid(row=0, column=0, sticky='nsew', padx=8, pady=8)
        self.right.grid(row=0, column=1, sticky='nsew', padx=8, pady=8)

        # make left panel scrollable so inputs remain usable on narrow windows
        self.left_canvas = tk.Canvas(self.left, highlightthickness=0)
        self.left_scroll = ttk.Scrollbar(self.left, orient='vertical', command=self.left_canvas.yview)
        self.left_inner = ttk.Frame(self.left_canvas)

        self.left_inner.bind('<Configure>', lambda e: self.left_canvas.configure(scrollregion=self.left_canvas.bbox('all')))
        # keep a list of labels that should wrap when the left panel resizes
        self._wrappable_labels = []
        def _update_wrappables(ev=None):
            try:
                w = max(80, self.left_inner.winfo_width() - 32)
            except Exception:
                return
            for lbl in list(self._wrappable_labels):
                try:
                    lbl.configure(wraplength=w)
                except Exception:
                    # some label types may use different option names
                    try:
                        lbl.configure(wrap_length=w)
                    except Exception:
                        pass
        # also call on configure (additive bind)
        self.left_inner.bind('<Configure>', _update_wrappables, add='+')
        self.left_canvas.create_window((0, 0), window=self.left_inner, anchor='nw')
        self.left_canvas.configure(yscrollcommand=self.left_scroll.set)

        self.left_canvas.pack(side='left', fill='both', expand=True)
        self.left_scroll.pack(side='right', fill='y')

        # Input widgets (placed inside scrollable left_inner)
        title = Label(self.left_inner, text='📈 Inputs', font=('Helvetica', 16))
        title.pack(pady=(10, 6))

        def make_row(parent, label_text, default):
            lbl = Label(parent, text=label_text)
            # register for dynamic wrapping
            try:
                self._wrappable_labels.append(lbl)
            except Exception:
                pass
            lbl.pack(anchor='w', padx=12, pady=(6, 0))
            ent = Entry(parent)
            ent.insert(0, str(default))
            ent.pack(fill='x', padx=12)
            return ent

        self.ent_ad_loads = make_row(self.left_inner, 'Number of Ad Loads (Leads)', 800)
        self.ent_cpl = make_row(self.left_inner, 'Cost Per Lead (CPL) ($)', 0.7)

        # Percent input helper: slider + percent entry + mini gauge
        def create_percent_input(parent, label_text, default_pct=40):
            lbl = Label(parent, text=label_text)
            try:
                self._wrappable_labels.append(lbl)
            except Exception:
                pass
            lbl.pack(anchor='w', padx=12, pady=(6, 0))

            row = ttk.Frame(parent) if not USING_CT else ctk.CTkFrame(parent)
            row.pack(fill='x', padx=12)

            # Entry showing percent (e.g., '40%')
            ent = Entry(row, width=8)
            ent.insert(0, f"{default_pct}%")
            ent.pack(side='left')

            # Slider
            if USING_CT:
                try:
                    slider = ctk.CTkSlider(row, from_=0, to=100, number_of_steps=100)
                except Exception:
                    slider = None
            else:
                slider = ttk.Scale(row, from_=0, to=100, orient='horizontal')
            if slider:
                slider.set(default_pct)
                # allow slider to expand when window resizes
                slider.pack(side='left', fill='x', expand=True, padx=(8, 8))

            # Mini gauge canvas
            gauge_w, gauge_h = 120, 60
            gauge_canvas = tk.Canvas(row, width=gauge_w, height=gauge_h, highlightthickness=0)
            gauge_canvas.pack(side='left')

            def _draw_mini_gauge(pct: float):
                # redraw gauge to fit current canvas size
                gauge_canvas.delete('all')
                # get current canvas size (fallback to initial values)
                cw = gauge_canvas.winfo_width() or gauge_w
                ch = gauge_canvas.winfo_height() or gauge_h
                pad = max(4, int(min(cw, ch) * 0.08))
                x0, y0 = pad, pad
                x1, y1 = cw - pad, ch * 2 - pad
                val = max(0.0, min(1.0, pct))
                extent = 180 * val
                # background arc
                gauge_canvas.create_arc(x0, y0, x1, y1, start=180, extent=180, style='arc', width=max(6, int(min(cw, ch)*0.12)), outline='#e6e6e6')
                color = '#16a34a' if val >= 0.7 else ('#f59e0b' if val >= 0.4 else '#dc2626')
                gauge_canvas.create_arc(x0, y0, x1, y1, start=180, extent=extent, style='arc', width=max(6, int(min(cw, ch)*0.12)), outline=color)
                gauge_canvas.create_text(cw/2, ch*0.55, text=f"{val*100:.0f}%", font=('Helvetica', max(8, int(min(cw, ch)*0.12)), 'bold'))

            # sync functions
            def on_slider_change(ev=None):
                try:
                    v = float(slider.get())
                except Exception:
                    return
                ent.delete(0, 'end')
                ent.insert(0, f"{v:.0f}%")
                _draw_mini_gauge(v/100.0)

            def on_entry_change(ev=None):
                s = ent.get().strip()
                if s.endswith('%'):
                    s = s[:-1]
                try:
                    v = float(s)
                except Exception:
                    return
                v = max(0.0, min(100.0, v))
                if slider:
                    try:
                        slider.set(v)
                    except Exception:
                        pass
                _draw_mini_gauge(v/100.0)

            # bind events
            if slider:
                if USING_CT and hasattr(slider, 'bind'):
                    slider.bind('<ButtonRelease-1>', on_slider_change)
                    slider.bind('<B1-Motion>', on_slider_change)
                else:
                    slider.configure(command=lambda v: on_slider_change())

            ent.bind('<FocusOut>', on_entry_change)
            ent.bind('<Return>', on_entry_change)

            # initial draw and bind resize to redraw gauge responsively
            _draw_mini_gauge(float(default_pct)/100.0)
            def _on_gauge_resize(ev):
                # when the canvas resizes, redraw using current percent
                try:
                    cur = float(ent.get().strip().rstrip('%'))
                    _draw_mini_gauge(cur/100.0)
                except Exception:
                    pass
            gauge_canvas.bind('<Configure>', _on_gauge_resize)

            return ent, slider, gauge_canvas

        self.ent_confirmation, self.slider_confirmation, self.gauge_confirmation = create_percent_input(self.left_inner, 'Confirmation Rate (%)', 40)
        self.ent_delivery, self.slider_delivery, self.gauge_delivery = create_percent_input(self.left_inner, 'Delivery Rate (%)', 25)
        self.ent_product_cost = make_row(self.left_inner, 'Product Cost per Unit ($)', 3.0)
        self.ent_selling_price = make_row(self.left_inner, 'Selling Price per Unit ($)', 23.0)
        self.ent_delivered_fee = make_row(self.left_inner, 'Delivery Fee per Order ($)', 6.5)
        self.ent_return_fee = make_row(self.left_inner, 'Return Fee per Order ($)', 0.0)

        calc_btn = Button(self.left_inner, text='🚀 Calculate', command=self.on_calculate)
        calc_btn.pack(pady=12, padx=12, anchor='e')

        # Results area
        self.result_title = Label(self.right, text='📊 Results', font=('Helvetica', 16))
        self.result_title.pack(pady=(10, 6))

        self.results_frame = Frame(self.right)
        self.results_frame.pack(fill='both', expand=True, padx=12, pady=6)

        self.metrics_text = None
        self.figure_canvas = None

        # initial message
        self.clear_results()

    def clear_results(self):
        for w in self.results_frame.winfo_children():
            try:
                w.destroy()
            except Exception:
                pass

        intro = ('Enter inputs on the left and click Calculate. ' 
                 'Results, quick analysis and charts will appear here.')
        if USING_CT:
            lbl = ctk.CTkLabel(self.results_frame, text=intro, wraplength=340)
        else:
            lbl = ttk.Label(self.results_frame, text=intro, wraplength=340)
        lbl.pack(pady=20)

    def on_calculate(self):
        try:
            inputs = {
                'ad_loads': float(self.ent_ad_loads.get()),
                'cpl': float(self.ent_cpl.get()),
                # read percent from slider if available, else accept entry string
                'confirmation_rate': (str(int(self.slider_confirmation.get())) + '%') if getattr(self, 'slider_confirmation', None) else self.ent_confirmation.get(),
                'delivery_rate': (str(int(self.slider_delivery.get())) + '%') if getattr(self, 'slider_delivery', None) else self.ent_delivery.get(),
                'product_cost': float(self.ent_product_cost.get()),
                'selling_price': float(self.ent_selling_price.get()),
                'delivered_fee': float(self.ent_delivered_fee.get()),
                'return_fee': float(self.ent_return_fee.get())
            }
        except Exception as e:
            self._show_error(f'Invalid input: {e}')
            return

        results = self.calculator.calculate_profitability(inputs)
        self._render_results(results)

    def _show_error(self, msg: str):
        self.clear_results()
        if USING_CT:
            lbl = ctk.CTkLabel(self.results_frame, text=msg, text_color='red')
        else:
            lbl = ttk.Label(self.results_frame, text=msg, foreground='red')
        lbl.pack(pady=20)

    def _render_results(self, results: Dict[str, float]):
        self.clear_results()

        # Top metrics
        header = ttk.Frame(self.results_frame) if not USING_CT else ctk.CTkFrame(self.results_frame)
        header.pack(fill='x', pady=(6, 12))

        def add_metric(parent, title, value):
            f = ttk.Frame(parent) if not USING_CT else ctk.CTkFrame(parent)
            f.pack(side='left', expand=True, fill='both', padx=6)
            lblt = ttk.Label(f, text=title) if not USING_CT else ctk.CTkLabel(f, text=title)
            lblt.pack()
            lblv = ttk.Label(f, text=value, font=('Helvetica', 14, 'bold')) if not USING_CT else ctk.CTkLabel(f, text=value, font=('Helvetica', 14, 'bold'))
            lblv.pack()

        add_metric(header, 'Total Delivered Orders', f"{results['delivered_orders']:,.0f}")
        add_metric(header, 'Net Profit', f"${results['net_profit']:,.2f}")
        add_metric(header, 'Profit per Delivered Item', f"${results['profit_per_delivered']:,.2f}")
        add_metric(header, 'Profit Margin (per item)', f"{results['profit_margin']:.1f}%")

        # Breakdown
        breakdown = ttk.Frame(self.results_frame) if not USING_CT else ctk.CTkFrame(self.results_frame)
        breakdown.pack(fill='both', expand=False, pady=6)

        left = ttk.Frame(breakdown) if not USING_CT else ctk.CTkFrame(breakdown)
        left.pack(side='left', fill='both', expand=True, padx=6)
        right = ttk.Frame(breakdown) if not USING_CT else ctk.CTkFrame(breakdown)
        right.pack(side='left', fill='both', expand=True, padx=6)

        # Revenue & Orders
        ttk.Label(left, text='Revenue & Orders', font=('Helvetica', 12, 'bold')).pack(anchor='w')
        rows = [
            ('Total Leads', f"{results['total_leads']:,.0f}"),
            ('Confirmed Orders', f"{results['confirmed_orders']:,.0f}"),
            ('Delivered Orders', f"{results['delivered_orders']:,.0f}"),
            ('Returned Orders', f"{results['returned_orders']:,.0f}"),
            ('Total Revenue', f"${results['total_revenue']:,.2f}")
        ]
        for k, v in rows:
            ttk.Label(left, text=f"{k}: {v}").pack(anchor='w')

        # Cost breakdown
        ttk.Label(right, text='Cost Breakdown', font=('Helvetica', 12, 'bold')).pack(anchor='w')
        costs = [
            ('Product Cost', results['total_product_cost']),
            ('Advertising Cost', results['total_ad_cost']),
            ('Delivery Fees', results['total_delivery_fees']),
            ('Return Fees', results['total_return_fees']),
            ('Total Costs', results['total_costs'])
        ]
        for k, v in costs:
            ttk.Label(right, text=f"{k}: ${v:,.2f}").pack(anchor='w')

        # Small analysis message
        analysis = ttk.Frame(self.results_frame) if not USING_CT else ctk.CTkFrame(self.results_frame)
        analysis.pack(fill='x', pady=8)
        if results['net_profit'] > 0:
            ttk.Label(analysis, text=f"✅ Profitable: ${results['net_profit']:,.2f}").pack(anchor='w')
        else:
            ttk.Label(analysis, text=f"❌ Not profitable: -${abs(results['net_profit']):,.2f}").pack(anchor='w')

        # Chart if matplotlib available
        if MATPLOTLIB:
            fig = Figure(figsize=(4, 3), tight_layout=True)
            ax = fig.add_subplot(121)
            labels = ['Product', 'Ads', 'Delivery', 'Returns', 'Profit']
            values = [
                results['total_product_cost'],
                results['total_ad_cost'],
                results['total_delivery_fees'],
                results['total_return_fees'],
                max(0.0, results['net_profit'])
            ]
            # filter zeros
            lab = []
            val = []
            for L, V in zip(labels, values):
                if V > 0:
                    lab.append(L)
                    val.append(V)
            ax.pie(val or [1], labels=lab or ['N/A'], autopct='%1.1f%%')
            ax.set_title('Cost Distribution')

            ax2 = fig.add_subplot(122)
            ax2.bar(['Leads', 'Confirmed', 'Delivered'], [results['total_leads'], results['confirmed_orders'], results['delivered_orders']])
            ax2.set_title('Order Funnel')

            if self.figure_canvas:
                try:
                    self.figure_canvas.get_tk_widget().destroy()
                except Exception:
                    pass

            canvas = FigureCanvasTkAgg(fig, master=self.results_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill='both', expand=True, pady=6)
            self.figure_canvas = canvas

    def run(self):
        self.root.mainloop()


def main():
    app = App()
    app.run()


if __name__ == '__main__':
    main()
