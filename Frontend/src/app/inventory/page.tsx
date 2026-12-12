"use client";

import { FormEvent, useCallback, useEffect, useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import {
  AlertTriangle,
  Pencil,
  Plus,
  Search,
  Trash2,
  TrendingUp,
  X,
} from "lucide-react";
import Navbar from "@/components/Navbar";
import { apiFetch } from "@/lib/api";
import { getToken, getUser } from "@/lib/auth";

interface MedicineBatch {
  id: string;
  batch_no: string;
  brand_name: string;
  generic_name: string;
  supplier_name: string;
  stock_quantity: number;
  usl_30d: string | number;
  cuc_bdt: string | number;
  puc_bdt: string | number;
  expiry_date: string;
}

const EMPTY_FORM = {
  batch_no: "",
  brand_name: "",
  generic_name: "",
  supplier_name: "",
  stock_quantity: "0",
  usl_30d: "0",
  cuc_bdt: "0",
  puc_bdt: "0",
  expiry_date: "",
};

function daysLeft(stock: number, usl30d: number): number | null {
  if (!usl30d || usl30d <= 0) return null;
  return Number(((stock / usl30d) * 30).toFixed(1));
}

function daysUntilExpiry(expiryDate: string): number {
  const diff = new Date(expiryDate).getTime() - Date.now();
  return Math.ceil(diff / (1000 * 60 * 60 * 24));
}

export default function InventoryPage() {
  const router = useRouter();
  const [batches, setBatches] = useState<MedicineBatch[]>([]);
  const [search, setSearch] = useState("");
  const [supplierFilter, setSupplierFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [isAdmin, setIsAdmin] = useState(false);

  // Modal state
  const [modalOpen, setModalOpen] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [form, setForm] = useState(EMPTY_FORM);
  const [saving, setSaving] = useState(false);

  const loadBatches = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const params = new URLSearchParams();
      if (search.trim()) params.set("search", search.trim());
      if (supplierFilter.trim()) params.set("supplier_name", supplierFilter.trim());
      const qs = params.toString() ? `?${params.toString()}` : "";
      const data = await apiFetch<MedicineBatch[]>(`/batches${qs}`);
      setBatches(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load batches");
    } finally {
      setLoading(false);
    }
  }, [search, supplierFilter]);

  useEffect(() => {
    if (!getToken()) {
      router.replace("/login");
      return;
    }
    setIsAdmin(getUser()?.role === "admin");
    loadBatches();
  }, [router, loadBatches]);

  const stats = useMemo(() => {
    let lowStock = 0;
    let expiringSoon = 0;
    let priceHikes = 0;
    for (const b of batches) {
      const dLeft = daysLeft(b.stock_quantity, Number(b.usl_30d));
      if (dLeft !== null && dLeft <= 15) lowStock++;
      if (daysUntilExpiry(b.expiry_date) <= 90) expiringSoon++;
      if (Number(b.puc_bdt) > 0 && Number(b.cuc_bdt) > Number(b.puc_bdt)) {
        priceHikes++;
      }
    }
    return { total: batches.length, lowStock, expiringSoon, priceHikes };
  }, [batches]);

  function openCreate() {
    setEditingId(null);
    setForm(EMPTY_FORM);
    setModalOpen(true);
  }

  function openEdit(b: MedicineBatch) {
    setEditingId(b.id);
    setForm({
      batch_no: b.batch_no,
      brand_name: b.brand_name,
      generic_name: b.generic_name,
      supplier_name: b.supplier_name,
      stock_quantity: String(b.stock_quantity),
      usl_30d: String(b.usl_30d),
      cuc_bdt: String(b.cuc_bdt),
      puc_bdt: String(b.puc_bdt),
      expiry_date: b.expiry_date,
    });
    setModalOpen(true);
  }

  async function handleSave(e: FormEvent) {
    e.preventDefault();
    setSaving(true);
    setError(null);
    const payload = {
      batch_no: form.batch_no,
      brand_name: form.brand_name,
      generic_name: form.generic_name,
      supplier_name: form.supplier_name,
      stock_quantity: Number(form.stock_quantity),
      usl_30d: Number(form.usl_30d),
      cuc_bdt: Number(form.cuc_bdt),
      puc_bdt: Number(form.puc_bdt),
      expiry_date: form.expiry_date,
    };

    try {
      if (editingId) {
        await apiFetch(`/batches/${editingId}`, {
          method: "PATCH",
          body: JSON.stringify(payload),
        });
      } else {
        await apiFetch("/batches", {
          method: "POST",
          body: JSON.stringify(payload),
        });
      }
      setModalOpen(false);
      await loadBatches();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save batch");
    } finally {
      setSaving(false);
    }
  }

  async function handleDelete(id: string, name: string) {
    if (!confirm(`Delete batch for ${name}?`)) return;
    try {
      await apiFetch(`/batches/${id}`, { method: "DELETE" });
      await loadBatches();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Delete failed");
    }
  }

  return (
    <div className="min-h-screen bg-slate-50">
      <Navbar />

      <main className="mx-auto max-w-7xl px-4 py-6 sm:px-6">
        <div className="mb-6 flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold text-slate-900">
              Medicine Inventory
            </h1>
            <p className="text-sm text-slate-600">
              Live stock velocity, expiry risk, and supplier cost tracking
            </p>
          </div>
          {isAdmin && (
            <button
              onClick={openCreate}
              className="flex items-center gap-1.5 rounded-lg bg-emerald-600 px-4 py-2 text-sm font-semibold text-white hover:bg-emerald-700"
            >
              <Plus className="h-4 w-4" />
              Add Batch
            </button>
          )}
        </div>

        {/* Summary Cards */}
        <div className="mb-6 grid grid-cols-2 gap-4 lg:grid-cols-4">
          <div className="rounded-xl border border-slate-200 bg-white p-4">
            <p className="text-xs font-medium text-slate-500">Total Batches</p>
            <p className="mt-1 text-2xl font-bold text-slate-900">
              {stats.total}
            </p>
          </div>
          <div className="rounded-xl border border-red-200 bg-red-50/50 p-4">
            <p className="text-xs font-medium text-red-700">
              Stockout Risk (&le;15d)
            </p>
            <p className="mt-1 text-2xl font-bold text-red-700">
              {stats.lowStock}
            </p>
          </div>
          <div className="rounded-xl border border-amber-200 bg-amber-50/50 p-4">
            <p className="text-xs font-medium text-amber-800">
              Expiring (&le;90d)
            </p>
            <p className="mt-1 text-2xl font-bold text-amber-800">
              {stats.expiringSoon}
            </p>
          </div>
          <div className="rounded-xl border border-purple-200 bg-purple-50/50 p-4">
            <p className="text-xs font-medium text-purple-800">
              Supplier Price Hikes
            </p>
            <p className="mt-1 text-2xl font-bold text-purple-800">
              {stats.priceHikes}
            </p>
          </div>
        </div>

        {/* Filters */}
        <div className="mb-4 flex flex-wrap gap-3">
          <div className="relative flex-1 min-w-[220px]">
            <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search brand, generic, or batch no..."
              className="w-full rounded-lg border border-slate-300 bg-white py-2 pl-9 pr-3 text-sm focus:border-emerald-500 focus:outline-none"
            />
          </div>
          <input
            type="text"
            value={supplierFilter}
            onChange={(e) => setSupplierFilter(e.target.value)}
            placeholder="Filter by supplier (e.g. Square Pharma)"
            className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm focus:border-emerald-500 focus:outline-none sm:w-64"
          />
        </div>

        {error && (
          <div className="mb-4 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
            {error}
          </div>
        )}

        {/* Table */}
        <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white shadow-sm">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-200 bg-slate-50 text-xs uppercase text-slate-600">
              <tr>
                <th className="px-4 py-3">Medicine</th>
                <th className="px-4 py-3">Batch / Supplier</th>
                <th className="px-4 py-3">Stock &amp; Velocity</th>
                <th className="px-4 py-3">Unit Cost (BDT)</th>
                <th className="px-4 py-3">Expiry</th>
                {isAdmin && <th className="px-4 py-3 text-right">Actions</th>}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {loading ? (
                <tr>
                  <td
                    colSpan={isAdmin ? 6 : 5}
                    className="px-4 py-8 text-center text-slate-500"
                  >
                    Loading inventory...
                  </td>
                </tr>
              ) : batches.length === 0 ? (
                <tr>
                  <td
                    colSpan={isAdmin ? 6 : 5}
                    className="px-4 py-8 text-center text-slate-500"
                  >
                    No medicine batches found.
                  </td>
                </tr>
              ) : (
                batches.map((b) => {
                  const dLeft = daysLeft(b.stock_quantity, Number(b.usl_30d));
                  const expDays = daysUntilExpiry(b.expiry_date);
                  const cuc = Number(b.cuc_bdt);
                  const puc = Number(b.puc_bdt);
                  const hiked = puc > 0 && cuc > puc;
                  const hikePct = hiked
                    ? (((cuc - puc) / puc) * 100).toFixed(1)
                    : null;

                  return (
                    <tr key={b.id} className="hover:bg-slate-50">
                      <td className="px-4 py-3">
                        <div className="font-semibold text-slate-900">
                          {b.brand_name}
                        </div>
                        <div className="text-xs text-slate-500">
                          {b.generic_name}
                        </div>
                      </td>
                      <td className="px-4 py-3">
                        <div className="font-mono text-xs text-slate-700">
                          {b.batch_no}
                        </div>
                        <div className="text-xs text-slate-500">
                          {b.supplier_name}
                        </div>
                      </td>
                      <td className="px-4 py-3">
                        <div className="font-medium text-slate-900">
                          {b.stock_quantity} units{" "}
                          <span className="text-xs font-normal text-slate-500">
                            ({Number(b.usl_30d)}/30d)
                          </span>
                        </div>
                        {dLeft !== null && (
                          <span
                            className={`mt-1 inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-medium ${
                              dLeft <= 15
                                ? "bg-red-100 text-red-700"
                                : "bg-emerald-50 text-emerald-700"
                            }`}
                          >
                            {dLeft <= 15 && (
                              <AlertTriangle className="h-3 w-3" />
                            )}
                            ~{dLeft}d left
                          </span>
                        )}
                      </td>
                      <td className="px-4 py-3">
                        <div className="font-medium text-slate-900">
                          ৳{cuc.toFixed(2)}
                        </div>
                        {hikePct && (
                          <span className="inline-flex items-center gap-0.5 text-xs font-medium text-purple-700">
                            <TrendingUp className="h-3 w-3" />+{hikePct}% vs ৳
                            {puc.toFixed(2)}
                          </span>
                        )}
                      </td>
                      <td className="px-4 py-3">
                        <div className="text-slate-900">{b.expiry_date}</div>
                        <span
                          className={`text-xs font-medium ${
                            expDays <= 0
                              ? "text-red-700"
                              : expDays <= 90
                              ? "text-amber-700"
                              : "text-slate-500"
                          }`}
                        >
                          {expDays <= 0 ? "Expired" : `${expDays}d remaining`}
                        </span>
                      </td>
                      {isAdmin && (
                        <td className="px-4 py-3 text-right">
                          <div className="inline-flex items-center gap-1">
                            <button
                              onClick={() => openEdit(b)}
                              className="rounded p-1.5 text-slate-500 hover:bg-slate-100 hover:text-slate-900"
                              title="Edit"
                            >
                              <Pencil className="h-4 w-4" />
                            </button>
                            <button
                              onClick={() => handleDelete(b.id, b.brand_name)}
                              className="rounded p-1.5 text-slate-500 hover:bg-red-50 hover:text-red-600"
                              title="Delete"
                            >
                              <Trash2 className="h-4 w-4" />
                            </button>
                          </div>
                        </td>
                      )}
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
      </main>

      {/* Add / Edit Modal */}
      {modalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
          <div className="w-full max-w-lg rounded-2xl bg-white p-6 shadow-xl">
            <div className="mb-4 flex items-center justify-between">
              <h2 className="text-lg font-bold text-slate-900">
                {editingId ? "Edit Medicine Batch" : "Add Medicine Batch"}
              </h2>
              <button
                onClick={() => setModalOpen(false)}
                className="rounded p-1 text-slate-400 hover:bg-slate-100"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            <form onSubmit={handleSave} className="grid grid-cols-2 gap-3">
              <div>
                <label className="mb-1 block text-xs font-medium text-slate-700">
                  Batch No
                </label>
                <input
                  required
                  value={form.batch_no}
                  onChange={(e) =>
                    setForm({ ...form, batch_no: e.target.value })
                  }
                  className="w-full rounded-lg border border-slate-300 px-3 py-1.5 text-sm"
                />
              </div>
              <div>
                <label className="mb-1 block text-xs font-medium text-slate-700">
                  Supplier Name
                </label>
                <input
                  required
                  value={form.supplier_name}
                  onChange={(e) =>
                    setForm({ ...form, supplier_name: e.target.value })
                  }
                  className="w-full rounded-lg border border-slate-300 px-3 py-1.5 text-sm"
                />
              </div>
              <div>
                <label className="mb-1 block text-xs font-medium text-slate-700">
                  Brand Name
                </label>
                <input
                  required
                  value={form.brand_name}
                  onChange={(e) =>
                    setForm({ ...form, brand_name: e.target.value })
                  }
                  className="w-full rounded-lg border border-slate-300 px-3 py-1.5 text-sm"
                />
              </div>
              <div>
                <label className="mb-1 block text-xs font-medium text-slate-700">
                  Generic Name
                </label>
                <input
                  required
                  value={form.generic_name}
                  onChange={(e) =>
                    setForm({ ...form, generic_name: e.target.value })
                  }
                  className="w-full rounded-lg border border-slate-300 px-3 py-1.5 text-sm"
                />
              </div>
              <div>
                <label className="mb-1 block text-xs font-medium text-slate-700">
                  Stock Quantity
                </label>
                <input
                  type="number"
                  min={0}
                  required
                  value={form.stock_quantity}
                  onChange={(e) =>
                    setForm({ ...form, stock_quantity: e.target.value })
                  }
                  className="w-full rounded-lg border border-slate-300 px-3 py-1.5 text-sm"
                />
              </div>
              <div>
                <label className="mb-1 block text-xs font-medium text-slate-700">
                  Units Sold (30d)
                </label>
                <input
                  type="number"
                  step="0.01"
                  min={0}
                  required
                  value={form.usl_30d}
                  onChange={(e) =>
                    setForm({ ...form, usl_30d: e.target.value })
                  }
                  className="w-full rounded-lg border border-slate-300 px-3 py-1.5 text-sm"
                />
              </div>
              <div>
                <label className="mb-1 block text-xs font-medium text-slate-700">
                  Current Unit Cost (BDT)
                </label>
                <input
                  type="number"
                  step="0.01"
                  min={0.01}
                  required
                  value={form.cuc_bdt}
                  onChange={(e) =>
                    setForm({ ...form, cuc_bdt: e.target.value })
                  }
                  className="w-full rounded-lg border border-slate-300 px-3 py-1.5 text-sm"
                />
              </div>
              <div>
                <label className="mb-1 block text-xs font-medium text-slate-700">
                  Previous Unit Cost (BDT)
                </label>
                <input
                  type="number"
                  step="0.01"
                  min={0}
                  required
                  value={form.puc_bdt}
                  onChange={(e) =>
                    setForm({ ...form, puc_bdt: e.target.value })
                  }
                  className="w-full rounded-lg border border-slate-300 px-3 py-1.5 text-sm"
                />
              </div>
              <div className="col-span-2">
                <label className="mb-1 block text-xs font-medium text-slate-700">
                  Expiry Date
                </label>
                <input
                  type="date"
                  required
                  value={form.expiry_date}
                  onChange={(e) =>
                    setForm({ ...form, expiry_date: e.target.value })
                  }
                  className="w-full rounded-lg border border-slate-300 px-3 py-1.5 text-sm"
                />
              </div>

              <div className="col-span-2 mt-2 flex justify-end gap-2">
                <button
                  type="button"
                  onClick={() => setModalOpen(false)}
                  className="rounded-lg border border-slate-200 px-4 py-2 text-sm text-slate-700 hover:bg-slate-50"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={saving}
                  className="rounded-lg bg-emerald-600 px-4 py-2 text-sm font-semibold text-white hover:bg-emerald-700 disabled:opacity-50"
                >
                  {saving ? "Saving..." : editingId ? "Update" : "Create"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}