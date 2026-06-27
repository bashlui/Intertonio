import type { ErrorComponentProps } from '@tanstack/react-router'

export function DefaultErrorComponent({ error, reset }: ErrorComponentProps) {
  const message =
    error instanceof Error ? error.message : 'An unexpected error occurred.'

  return (
    <div className="flex min-h-[50vh] items-center justify-center p-8">
      <div className="max-w-lg rounded-lg border border-red-200 bg-red-50 p-6 text-center">
        <h2 className="mb-2 text-xl font-semibold text-red-800">
          Something went wrong
        </h2>
        <p className="mb-4 text-sm text-red-700">{message}</p>
        <button
          type="button"
          onClick={reset}
          className="rounded bg-red-600 px-4 py-2 text-sm font-medium text-white hover:bg-red-700"
        >
          Try again
        </button>
      </div>
    </div>
  )
}

export function NotFoundComponent() {
  return (
    <div className="flex min-h-[50vh] items-center justify-center p-8">
      <div className="max-w-lg rounded-lg border border-gray-200 bg-gray-50 p-6 text-center">
        <h2 className="mb-2 text-xl font-semibold text-gray-800">
          Page not found
        </h2>
        <p className="text-sm text-gray-600">
          The page you're looking for doesn't exist.
        </p>
      </div>
    </div>
  )
}
