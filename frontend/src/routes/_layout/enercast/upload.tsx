import { createFileRoute } from "@tanstack/react-router"
import { FileUp, Loader2, UploadCloud } from "lucide-react"
import { useEffect, useState } from "react"
import { toast } from "sonner"

import { EnerCastService } from "@/client/sdk.gen"
import type { RegionPublic } from "@/client/schemas.gen"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"

export const Route = createFileRoute("/_layout/enercast/upload")({
  component: EnerCastUpload,
})

function EnerCastUpload() {
  const [regions, setRegions] = useState<RegionPublic[]>([])
  const [regionId, setRegionId] = useState("")
  const [name, setName] = useState("")
  const [description, setDescription] = useState("")
  const [file, setFile] = useState<File | null>(null)
  const [isLoadingRegions, setIsLoadingRegions] = useState(true)
  const [isSubmitting, setIsSubmitting] = useState(false)

  useEffect(() => {
    async function loadRegions() {
      try {
        const response = await EnerCastService.readRegions()
        setRegions(response.data ?? [])
      } catch {
        toast.error("Could not load regions")
      } finally {
        setIsLoadingRegions(false)
      }
    }

    loadRegions()
  }, [])

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()

    if (!name.trim()) {
      toast.error("Please enter model name")
      return
    }

    if (!regionId) {
      toast.error("Please select region")
      return
    }

    if (!file) {
      toast.error("Please upload CSV file")
      return
    }

    setIsSubmitting(true)

    try {
      await EnerCastService.createTrainingRequest({
        formData: {
          name,
          description,
          region_id: regionId,
          file,
        },
      })

      toast.success("Data uploaded. Model training request created.")

      setName("")
      setDescription("")
      setRegionId("")
      setFile(null)
    } catch {
      toast.error("Upload failed. Please check your CSV file.")
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <div className="mx-auto flex w-full max-w-4xl flex-col gap-8 p-6">
      <div>
        <h1 className="text-3xl font-semibold tracking-tight">
          EnerCast Data Upload
        </h1>
        <p className="mt-2 text-muted-foreground">
          Create a training request by selecting a region and uploading hourly
          aggregated energy consumption data.
        </p>
      </div>

      <div className="rounded-xl border bg-card text-card-foreground shadow-sm">
        <div className="border-b p-6">
          <div className="flex items-start gap-4">
            <div className="rounded-lg bg-muted p-3">
              <UploadCloud className="size-6" />
            </div>
            <div>
              <h2 className="text-xl font-semibold">Upload training data</h2>
              <p className="mt-1 text-sm text-muted-foreground">
                CSV file must contain hourly data with columns:{" "}
                <span className="font-medium text-foreground">hour</span> and{" "}
                <span className="font-medium text-foreground">energy_sum</span>.
              </p>
            </div>
          </div>
        </div>

        <form onSubmit={handleSubmit} className="space-y-6 p-6">
          <div className="grid gap-2">
            <label htmlFor="name" className="text-sm font-medium">
              Model name
            </label>
            <Input
              id="name"
              placeholder="Example: Almaty hourly energy model"
              value={name}
              onChange={(event) => setName(event.target.value)}
            />
          </div>

          <div className="grid gap-2">
            <label htmlFor="description" className="text-sm font-medium">
              Description
            </label>
            <textarea
              id="description"
              className="min-h-24 rounded-md border border-input bg-background px-3 py-2 text-sm shadow-xs outline-none transition-colors placeholder:text-muted-foreground focus-visible:border-ring focus-visible:ring-[3px] focus-visible:ring-ring/50 disabled:cursor-not-allowed disabled:opacity-50"
              placeholder="Optional short description"
              value={description}
              onChange={(event) => setDescription(event.target.value)}
            />
          </div>

          <div className="grid gap-2">
            <label htmlFor="region" className="text-sm font-medium">
              Region
            </label>
            <select
              id="region"
              className="h-9 rounded-md border border-input bg-background px-3 py-1 text-sm shadow-xs outline-none transition-colors focus-visible:border-ring focus-visible:ring-[3px] focus-visible:ring-ring/50 disabled:cursor-not-allowed disabled:opacity-50"
              value={regionId}
              disabled={isLoadingRegions}
              onChange={(event) => setRegionId(event.target.value)}
            >
              <option value="">
                {isLoadingRegions ? "Loading regions..." : "Select region"}
              </option>
              {regions.map((region) => (
                <option key={region.id} value={region.id}>
                  {region.name}
                </option>
              ))}
            </select>
          </div>

          <div className="grid gap-2">
            <label htmlFor="file" className="text-sm font-medium">
              Energy CSV file
            </label>

            <div className="rounded-lg border border-dashed bg-muted/30 p-6">
              <div className="flex flex-col items-center justify-center gap-3 text-center">
                <FileUp className="size-8 text-muted-foreground" />
                <div>
                  <p className="text-sm font-medium">
                    Upload hourly aggregated CSV file
                  </p>
                  <p className="text-xs text-muted-foreground">
                    Required format: hour, energy_sum
                  </p>
                </div>

                <Input
                  id="file"
                  type="file"
                  accept=".csv"
                  className="max-w-sm bg-background"
                  onChange={(event) => {
                    setFile(event.target.files?.[0] ?? null)
                  }}
                />

                {file && (
                  <p className="text-xs text-muted-foreground">
                    Selected: {file.name}
                  </p>
                )}
              </div>
            </div>
          </div>

          <div className="flex justify-end">
            <Button type="submit" disabled={isSubmitting}>
              {isSubmitting && <Loader2 className="size-4 animate-spin" />}
              {isSubmitting ? "Uploading..." : "Create training request"}
            </Button>
          </div>
        </form>
      </div>
    </div>
  )
}