import { describe, it, expect } from 'vitest'
import { getRouter } from './router'

describe('getRouter', () => {
  it('returns a router instance', () => {
    const router = getRouter()
    expect(router).toBeDefined()
  })

  it('has scroll restoration enabled', () => {
    const router = getRouter()
    expect(router.options.scrollRestoration).toBe(true)
  })

  it('has intent-based preloading', () => {
    const router = getRouter()
    expect(router.options.defaultPreload).toBe('intent')
  })

  it('has zero preload stale time', () => {
    const router = getRouter()
    expect(router.options.defaultPreloadStaleTime).toBe(0)
  })

  it('has the index route registered', () => {
    const router = getRouter()
    const routes = router.routeTree.children
    expect(routes).toBeDefined()
  })
})
