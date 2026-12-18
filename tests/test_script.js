const assert = require("node:assert/strict")
const fs = require("node:fs")
const path = require("node:path")
const test = require("node:test")

function loadMixin() {
  const jsDir = path.resolve(__dirname, "..", "djvue", "static", "vue", "js")
  const lodash = require(path.join(jsDir, "lodash.js"))
  const scriptCode = fs.readFileSync(path.join(jsDir, "script.js"), "utf8")
  const factory = new Function("_", "uploadURL", `${scriptCode}\nreturn djVueMixin`)
  return factory(lodash, "/upload/")
}

function createObserverSpy() {
  const calls = []
  return {
    calls,
    setErrors(payload) {
      calls.push(payload)
    },
  }
}

function createVm(mixin, form, refs) {
  const instance = {
    form,
    nonFieldErrors: [],
    $refs: refs,
  }
  for (const [name, fn] of Object.entries(mixin.methods)) {
    instance[name] = fn.bind(instance)
  }
  return instance
}

const mixin = loadMixin()

test("renderFormsetErrors maps indexed row errors onto the formset observer", () => {
  const formRef = createObserverSpy()
  const addressesRef = createObserverSpy()
  const instance = createVm(
    mixin,
    { addresses: [{ country: null, zip_code: null }, { country: null, zip_code: null }] },
    { form: formRef, addresses: addressesRef }
  )

  instance.renderFormsetErrors({
    addresses: [{ country: ["This field is required."] }, { zip_code: ["Invalid zip."] }],
  })

  assert.deepEqual(addressesRef.calls[0], { "country-0": ["This field is required."] })
  assert.deepEqual(addressesRef.calls[2], { "zip_code-1": ["Invalid zip."] })
})

test("renderFieldErrors skips non-array formset errors instead of throwing", () => {
  const formRef = createObserverSpy()
  const addressesRef = createObserverSpy()
  const instance = createVm(
    mixin,
    { addresses: [], email: null },
    { form: formRef, addresses: addressesRef }
  )

  instance.renderFieldErrors({
    addresses: { non_field_errors: ["Duplicate address."] },
    email: ["Enter a valid email address."],
  })

  assert.equal(addressesRef.calls.length, 0)
  assert.deepEqual(formRef.calls, [{ email: ["Enter a valid email address."] }])
})

test("renderFieldErrors handles array fields without a dedicated observer ref", () => {
  const formRef = createObserverSpy()
  const instance = createVm(
    mixin,
    { tags: [], email: null },
    { form: formRef }
  )

  instance.renderFieldErrors({
    tags: ["Select a valid choice."],
    email: ["This field is required."],
  })

  assert.deepEqual(formRef.calls, [
    {
      tags: ["Select a valid choice."],
      email: ["This field is required."],
    },
  ])
})

test("renderFieldErrors skips non-object items in formset error arrays", () => {
  const formRef = createObserverSpy()
  const addressesRef = createObserverSpy()
  const instance = createVm(
    mixin,
    { addresses: [] },
    { form: formRef, addresses: addressesRef }
  )

  instance.renderFieldErrors({
    addresses: ["This list may not be empty."],
  })

  assert.equal(addressesRef.calls.length, 0)
  assert.deepEqual(formRef.calls, [{ addresses: ["This list may not be empty."] }])
})

test("renderFormsetErrors skips null entries alongside valid row error objects", () => {
  const formRef = createObserverSpy()
  const addressesRef = createObserverSpy()
  const instance = createVm(
    mixin,
    { addresses: [{ country: null }, { country: null }] },
    { form: formRef, addresses: addressesRef }
  )

  instance.renderFormsetErrors({
    addresses: [null, { country: ["This field is required."] }],
  })

  assert.deepEqual(addressesRef.calls[0], { "country-1": ["This field is required."] })
})
